"""
Logging Configuration Module

Structured logging for production-grade monitoring and debugging.

MONITORING & OBSERVABILITY:
============================================

1. LOGGING LEVELS:
   - DEBUG: Detailed information for diagnosing problems
   - INFO: General informational messages
   - WARNING: Warning messages for potentially harmful situations
   - ERROR: Error messages for serious problems
   - CRITICAL: Critical messages for very serious errors

2. STRUCTURED LOGGING:
   - JSON format for easy parsing by log aggregation tools
   - Include contextual information (user_id, request_id, etc.)
   - Enables filtering and searching in production

3. LOG AGGREGATION (Production):
   - ELK Stack (Elasticsearch, Logstash, Kibana)
   - Splunk
   - CloudWatch (AWS)
   - Google Cloud Logging
   - Datadog
   
4. DISTRIBUTED TRACING:
   - Correlation IDs to trace requests across services
   - OpenTelemetry for distributed tracing
   - Jaeger or Zipkin for trace visualization
   
5. ALERTING:
   - Set up alerts on ERROR and CRITICAL logs
   - Monitor error rates and patterns
   - PagerDuty, Opsgenie for incident management
"""

import logging
import sys
from pythonjsonlogger import jsonlogger
from app.common.config import settings


def setup_logging():
    """Configure application logging"""
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, settings.log_level.upper()))
    
    # Create console handler
    handler = logging.StreamHandler(sys.stdout)
    
    # JSON formatter for structured logging
    formatter = jsonlogger.JsonFormatter(
        '%(asctime)s %(name)s %(levelname)s %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    return logger


# Initialize logger
logger = setup_logging()
