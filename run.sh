
#!/bin/bash

echo "Sayfa adresi: https://$CODESPACE_NAME-8000.$GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN/"

uvicorn src.api:app --host 0.0.0.0 --port 8000

