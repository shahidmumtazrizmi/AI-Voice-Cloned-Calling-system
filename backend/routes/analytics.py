from fastapi import APIRouter, HTTPException, Query
from datetime import datetime, timedelta
from typing import List, Optional
from models import AnalyticsTimeRange, CallAnalytics
from utils.firebase import FirebaseManager
from utils.validation import ValidationManager
from collections import defaultdict

router = APIRouter()

@router.get("/call-metrics", response_model=CallAnalytics)
async def get_call_metrics(
    start_date: datetime = Query(default=None),
    end_date: datetime = Query(default=None),
    customer_id: Optional[str] = None
):
    """Get call metrics for specified time range"""
    # Set default date range if not provided
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        start_date = end_date - timedelta(days=30)

    # Validate date range
    valid_range, error_message = ValidationManager.validate_analytics_request(start_date, end_date)
    if not valid_range:
        raise HTTPException(status_code=400, detail=error_message)

    try:
        # Get call logs for the specified period
        call_logs = await FirebaseManager.get_call_logs(
            customer_id=customer_id,
            start_date=start_date,
            end_date=end_date
        )

        if not call_logs:
            return CallAnalytics(
                total_calls=0,
                success_rate=0.0,
                average_duration=0.0,
                calls_by_outcome={},
                daily_trends=[]
            )

        # Calculate metrics
        total_calls = len(call_logs)
        successful_calls = sum(1 for log in call_logs if log['outcome'] == 'answered')
        total_duration = sum(log['duration'] for log in call_logs)

        # Calculate success rate and average duration
        success_rate = (successful_calls / total_calls) * 100 if total_calls > 0 else 0
        average_duration = total_duration / total_calls if total_calls > 0 else 0

        # Group calls by outcome
        calls_by_outcome = defaultdict(int)
        for log in call_logs:
            calls_by_outcome[log['outcome']] += 1

        # Calculate daily trends
        daily_trends = calculate_daily_trends(call_logs, start_date, end_date)

        return CallAnalytics(
            total_calls=total_calls,
            success_rate=round(success_rate, 2),
            average_duration=round(average_duration, 2),
            calls_by_outcome=dict(calls_by_outcome),
            daily_trends=daily_trends
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/customer-metrics")
async def get_customer_metrics(
    start_date: datetime = Query(default=None),
    end_date: datetime = Query(default=None)
):
    """Get customer-related metrics"""
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        start_date = end_date - timedelta(days=30)

    try:
        # Get all customers
        customers = await FirebaseManager.list_customers()
        
        # Get call logs for the period
        call_logs = await FirebaseManager.get_call_logs(
            start_date=start_date,
            end_date=end_date
        )

        # Calculate metrics
        total_customers = len(customers)
        active_customers = len(set(log['customer_id'] for log in call_logs))
        new_customers = sum(1 for customer in customers 
                          if start_date <= customer['created_at'] <= end_date)

        # Calculate customer engagement metrics
        customer_call_counts = defaultdict(int)
        for log in call_logs:
            customer_call_counts[log['customer_id']] += 1

        avg_calls_per_customer = sum(customer_call_counts.values()) / len(customer_call_counts) \
            if customer_call_counts else 0

        return {
            "total_customers": total_customers,
            "active_customers": active_customers,
            "new_customers": new_customers,
            "average_calls_per_customer": round(avg_calls_per_customer, 2),
            "customer_engagement_distribution": calculate_engagement_distribution(customer_call_counts)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def calculate_daily_trends(call_logs: List[dict], start_date: datetime, end_date: datetime) -> List[dict]:
    """Calculate daily call trends"""
    daily_stats = defaultdict(lambda: {
        'total_calls': 0,
        'successful_calls': 0,
        'total_duration': 0
    })

    # Initialize all dates in range
    current_date = start_date
    while current_date <= end_date:
        daily_stats[current_date.date()]
        current_date += timedelta(days=1)

    # Aggregate daily statistics
    for log in call_logs:
        call_date = log['call_timestamp'].date()
        daily_stats[call_date]['total_calls'] += 1
        if log['outcome'] == 'answered':
            daily_stats[call_date]['successful_calls'] += 1
        daily_stats[call_date]['total_duration'] += log['duration']

    # Format results
    trends = [
        {
            'date': date.isoformat(),
            'total_calls': stats['total_calls'],
            'success_rate': (stats['successful_calls'] / stats['total_calls'] * 100) \
                if stats['total_calls'] > 0 else 0,
            'average_duration': (stats['total_duration'] / stats['total_calls']) \
                if stats['total_calls'] > 0 else 0
        }
        for date, stats in sorted(daily_stats.items())
    ]

    return trends

def calculate_engagement_distribution(call_counts: dict) -> dict:
    """Calculate customer engagement distribution"""
    if not call_counts:
        return {
            "low": 0,
            "medium": 0,
            "high": 0
        }

    distribution = {
        "low": 0,    # 1-2 calls
        "medium": 0, # 3-5 calls
        "high": 0    # >5 calls
    }

    for count in call_counts.values():
        if count <= 2:
            distribution["low"] += 1
        elif count <= 5:
            distribution["medium"] += 1
        else:
            distribution["high"] += 1

    return distribution