"""
예제 Azure Python 코드 (보안 취약점 포함)
이 파일은 테스트 목적으로 보안 취약점을 포함하고 있습니다.
"""

# ⚠️ 보안 취약점 예시 1: 하드코딩된 Access Key
from azure.storage.blob import BlobServiceClient

storage_account_key = "your_storage_account_key_here"  # ❌ 하드코딩된 키
connection_string = f"DefaultEndpointsProtocol=https;AccountName=mystorageaccount;AccountKey={storage_account_key};EndpointSuffix=core.windows.net"

blob_service_client = BlobServiceClient.from_connection_string(connection_string)


# ⚠️ 보안 취약점 예시 2: 하드코딩된 Secret
def get_secret_from_key_vault():
    from azure.keyvault.secrets import SecretClient
    from azure.identity import ClientSecretCredential
    
    tenant_id = "your-tenant-id"
    client_id = "your-client-id"
    client_secret = "your-client-secret-here"  # ❌ 하드코딩된 Secret
    
    credential = ClientSecretCredential(tenant_id, client_id, client_secret)
    secret_client = SecretClient(vault_url="https://myvault.vault.azure.net/", credential=credential)
    return secret_client.get_secret("my-secret")


# ✅ 개선된 코드 예시: Managed Identity 사용
def improved_get_secret_from_key_vault():
    from azure.keyvault.secrets import SecretClient
    from azure.identity import DefaultAzureCredential
    
    # Managed Identity 사용 (권장)
    credential = DefaultAzureCredential()
    secret_client = SecretClient(vault_url="https://myvault.vault.azure.net/", credential=credential)
    return secret_client.get_secret("my-secret")


# ⚠️ 보안 취약점 예시 3: Connection String 하드코딩
DATABASE_CONNECTION_STRING = "Server=tcp:myserver.database.windows.net,1433;Database=mydb;User ID=myuser;Password=mypassword;Encrypt=True;"  # ❌ 하드코딩된 연결 문자열


# ✅ 개선된 코드: 환경 변수 또는 Azure Key Vault 사용
import os
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

def get_database_connection_string():
    """Key Vault에서 연결 문자열 가져오기 (권장)"""
    credential = DefaultAzureCredential()
    secret_client = SecretClient(
        vault_url=os.getenv("AZURE_KEY_VAULT_URL"),
        credential=credential
    )
    return secret_client.get_secret("database-connection-string").value