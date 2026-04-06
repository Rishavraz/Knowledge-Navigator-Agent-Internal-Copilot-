"""
Data Connector Scheduler — Automated indexing from multiple sources
"""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List

logger = logging.getLogger(__name__)

class DataConnectorScheduler:
    """Schedule and manage automated data synchronization."""
    
    def __init__(self):
        self.last_sync = {}
        self.sync_interval = timedelta(hours=6)  # Sync every 6 hours
    
    async def sync_all_sources(self) -> Dict:
        """Sync all configured data sources."""
        results = {
            "timestamp": datetime.utcnow().isoformat(),
            "sources": {}
        }
        
        # SharePoint sync
        try:
            from app.connectors.sharepoint_connector import fetch_sharepoint_documents
            from app.services.ingestion import ingest_from_sharepoint
            
            docs = fetch_sharepoint_documents()
            if docs:
                chunks = ingest_from_sharepoint(docs)
                results["sources"]["sharepoint"] = {
                    "status": "success",
                    "documents": len(docs),
                    "chunks": chunks
                }
                self.last_sync["sharepoint"] = datetime.utcnow()
        except Exception as e:
            logger.error(f"SharePoint sync failed: {e}")
            results["sources"]["sharepoint"] = {"status": "error", "message": str(e)}
        
        # Add more connectors here (Teams, OneDrive, etc.)
        
        return results
    
    async def schedule_periodic_sync(self):
        """Run periodic synchronization."""
        while True:
            logger.info("🔄 Starting scheduled data sync...")
            results = await self.sync_all_sources()
            logger.info(f"✅ Sync complete: {results}")
            
            await asyncio.sleep(self.sync_interval.total_seconds())
    
    def should_sync(self, source: str) -> bool:
        """Check if source needs syncing."""
        if source not in self.last_sync:
            return True
        
        elapsed = datetime.utcnow() - self.last_sync[source]
        return elapsed >= self.sync_interval

# Global scheduler instance
_scheduler = None

def get_scheduler() -> DataConnectorScheduler:
    """Get scheduler singleton."""
    global _scheduler
    if _scheduler is None:
        _scheduler = DataConnectorScheduler()
    return _scheduler
