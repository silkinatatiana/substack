import json
import logging
from datetime import datetime, timezone


class JsonFormatter(logging.Formatter):

    def format(self, record):
        event = {
            'timestamp': datetime.fromtimestamp(
                record.created,
                tz=timezone.utc,
            ).isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'service': 'substack',
        }

        if record.exc_info:
            event['exception'] = self.formatException(
                record.exc_info
            )

        return json.dumps(event, ensure_ascii=False)