from firebase_admin import firestore, storage
from datetime import datetime
from typing import Dict, Any, Optional, List

db = firestore.client()

class FirebaseManager:
    @staticmethod
    async def create_customer(customer_data: Dict[str, Any]) -> str:
        doc_ref = db.collection('customers').document()
        customer_data.update({
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'is_deleted': False
        })
        doc_ref.set(customer_data)
        return doc_ref.id

    @staticmethod
    async def update_customer(customer_id: str, customer_data: Dict[str, Any]) -> bool:
        doc_ref = db.collection('customers').document(customer_id)
        if not doc_ref.get().exists:
            return False
        
        customer_data['updated_at'] = datetime.utcnow()
        doc_ref.update(customer_data)
        return True

    @staticmethod
    async def get_customer(customer_id: str) -> Optional[Dict[str, Any]]:
        doc_ref = db.collection('customers').document(customer_id)
        doc = doc_ref.get()
        if not doc.exists or doc.to_dict().get('is_deleted', False):
            return None
        customer_data = doc.to_dict()
        customer_data['id'] = doc.id
        return customer_data

    @staticmethod
    async def list_customers(limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        query = (db.collection('customers')
                .where('is_deleted', '==', False)
                .order_by('created_at', direction=firestore.Query.DESCENDING)
                .offset(offset)
                .limit(limit))
        
        customers = []
        for doc in query.stream():
            customer_data = doc.to_dict()
            customer_data['id'] = doc.id
            customers.append(customer_data)
        return customers

    @staticmethod
    async def delete_customer(customer_id: str) -> bool:
        doc_ref = db.collection('customers').document(customer_id)
        if not doc_ref.get().exists:
            return False
        
        # Soft delete
        doc_ref.update({
            'is_deleted': True,
            'updated_at': datetime.utcnow()
        })
        return True

    @staticmethod
    async def create_call_log(call_data: Dict[str, Any]) -> str:
        doc_ref = db.collection('call_logs').document()
        call_data['created_at'] = datetime.utcnow()
        doc_ref.set(call_data)
        return doc_ref.id

    @staticmethod
    async def get_call_logs(customer_id: Optional[str] = None, 
                           start_date: Optional[datetime] = None,
                           end_date: Optional[datetime] = None,
                           limit: int = 100) -> List[Dict[str, Any]]:
        query = db.collection('call_logs')
        
        if customer_id:
            query = query.where('customer_id', '==', customer_id)
        if start_date:
            query = query.where('call_timestamp', '>=', start_date)
        if end_date:
            query = query.where('call_timestamp', '<=', end_date)
            
        query = query.order_by('call_timestamp', direction=firestore.Query.DESCENDING).limit(limit)
        
        logs = []
        for doc in query.stream():
            log_data = doc.to_dict()
            log_data['id'] = doc.id
            logs.append(log_data)
        return logs

    @staticmethod
    async def upload_audio_file(file_data: bytes, filename: str) -> str:
        bucket = storage.bucket()
        blob = bucket.blob(f'audio/{filename}')
        blob.upload_from_string(file_data)
        return blob.public_url