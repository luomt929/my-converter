import os
import requests
import time
from typing import Optional, Dict, Any

class CloudConverter:
    """
    Client for cloud-based file conversion (using ConvertAPI).
    """
    
    BASE_URL = "https://v2.convertapi.com"
    
    def __init__(self, api_secret: str):
        self.api_secret = api_secret
        if not self.api_secret:
            raise ValueError("API Secret is required")

    def get_user_info(self) -> Dict[str, Any]:
        """
        Check API connectivity and get user info (remaining seconds/credits).
        """
        try:
            url = f"{self.BASE_URL}/user?Secret={self.api_secret}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Connection check failed: {e}")
            return None

    def convert(self, file_obj, from_format: str, to_format: str) -> Optional[bytes]:
        """
        Upload file and convert it. Returns the file content as bytes.
        """
        try:
            # Construct URL: e.g., https://v2.convertapi.com/convert/docx/to/pdf?Secret=...
            url = f"{self.BASE_URL}/convert/{from_format}/to/{to_format}"
            
            params = {
                'Secret': self.api_secret,
                'StoreFile': 'true' # Temporarily store to download
            }
            
            files = {
                'File': file_obj
            }

            print(f"Uploading and converting: {from_format} -> {to_format}...")
            response = requests.post(url, params=params, files=files, timeout=300) # 5 min timeout for large files
            
            if response.status_code != 200:
                print(f"Conversion failed: {response.text}")
                try:
                    err = response.json()
                    raise Exception(err.get('Message', 'Unknown error'))
                except:
                    raise Exception(f"HTTP Error {response.status_code}")

            data = response.json()
            
            # Get download URL from response
            if 'Files' in data and len(data['Files']) > 0:
                download_url = data['Files'][0]['Url']
                filename = data['Files'][0]['FileName']
                print(f"Conversion success! Downloading {filename}...")
                
                # Download the result
                file_res = requests.get(download_url)
                file_res.raise_for_status()
                return file_res.content, filename
            else:
                raise Exception("No file returned from API")

        except Exception as e:
            print(f"Error during conversion: {str(e)}")
            raise e

def get_supported_formats(file_ext: str) -> list:
    """
    Refined suggestion list based on common use cases
    """
    ext = file_ext.lower().replace('.', '')
    
    matrix = {
        # Documents
        'docx': ['pdf', 'txt', 'html', 'jpg'],
        'doc': ['docx', 'pdf', 'txt'],
        'pdf': ['docx', 'txt', 'jpg', 'png', 'pptx', 'xlsx'],
        'xlsx': ['pdf', 'csv', 'html'],
        'pptx': ['pdf', 'jpg', 'png', 'mp4'],
        'txt': ['pdf', 'docx'],
        'md': ['docx', 'pdf', 'html'],
        
        # Images
        'jpg': ['png', 'pdf', 'webp'],
        'jpeg': ['png', 'pdf', 'webp'],
        'png': ['jpg', 'pdf', 'webp', 'ico'],
        'webp': ['jpg', 'png'],
        'svg': ['png', 'jpg', 'pdf'],
        'heic': ['jpg', 'png'],
        
        # Audio
        'wav': ['mp3', 'm4a', 'flac'],
        'mp3': ['wav', 'm4a'],
        'm4a': ['mp3', 'wav'],
        'ogg': ['mp3'],
        
        # Video
        'mp4': ['mp3', 'gif', 'avi', 'mov'],
        'mov': ['mp4', 'mp3', 'gif'],
        'avi': ['mp4'],
        'mkv': ['mp4'],
        'webm': ['mp4', 'mp3']
    }
    
    return matrix.get(ext, [])
