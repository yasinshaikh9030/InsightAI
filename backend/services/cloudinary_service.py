import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

def _get_credentials():
    """
    Retrieves Cloudinary credentials from environment, reloading .env if necessary.
    """
    base_dir = Path(__file__).resolve().parent.parent
    dotenv_path = base_dir / ".env"
    if dotenv_path.exists():
        load_dotenv(dotenv_path, override=True)

    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
    api_key = os.getenv("CLOUDINARY_API_KEY")
    api_secret = os.getenv("CLOUDINARY_API_SECRET")
    cloudinary_url = os.getenv("CLOUDINARY_URL")

    return {
        "cloud_name": cloud_name,
        "api_key": api_key,
        "api_secret": api_secret,
        "cloudinary_url": cloudinary_url
    }

def _init_cloudinary():
    """
    Initializes Cloudinary configuration with active environment settings.
    """
    creds = _get_credentials()
    if creds["cloudinary_url"]:
        cloudinary.config(cloudinary_url=creds["cloudinary_url"])
    elif creds["cloud_name"] and creds["api_key"] and creds["api_secret"]:
        cloudinary.config(
            cloud_name=creds["cloud_name"],
            api_key=creds["api_key"],
            api_secret=creds["api_secret"],
            secure=True
        )

# Initialize on module load
_init_cloudinary()

def is_cloudinary_configured() -> bool:
    """
    Checks if Cloudinary credentials have been provided.
    """
    creds = _get_credentials()
    if creds["cloudinary_url"]:
        return True
    return bool(creds["cloud_name"] and creds["api_key"] and creds["api_secret"])

def upload_file_to_cloudinary(
    file_path: Path | str,
    folder: str = "insight_ai/files",
    public_id: Optional[str] = None,
    resource_type: str = "auto"
) -> Dict[str, Any]:
    """
    Uploads a local file (e.g. PDF or CSV) to Cloudinary.
    
    Args:
        file_path: Path to the local file.
        folder: Cloudinary folder path.
        public_id: Optional custom public ID for the uploaded asset.
        resource_type: Cloudinary resource type ('auto', 'raw', 'image').

    Returns:
        Dict containing upload response (url, secure_url, public_id, bytes, etc.)
    """
    if not is_cloudinary_configured():
        logger.warning("Cloudinary credentials are not configured. Skipping remote upload.")
        return {
            "url": None,
            "secure_url": None,
            "public_id": None,
            "status": "not_configured",
            "message": "Cloudinary credentials not set in backend/.env"
        }

    # Ensure Cloudinary is initialized with active credentials
    _init_cloudinary()

    file_path_str = str(file_path)
    upload_options = {
        "folder": folder,
        "resource_type": resource_type,
        "use_filename": True,
        "unique_filename": True
    }
    if public_id:
        upload_options["public_id"] = public_id

    try:
        response = cloudinary.uploader.upload(file_path_str, **upload_options)
        return {
            "url": response.get("url"),
            "secure_url": response.get("secure_url"),
            "public_id": response.get("public_id"),
            "bytes": response.get("bytes"),
            "format": response.get("format"),
            "status": "success"
        }
    except Exception as e:
        logger.error(f"Failed to upload {file_path_str} to Cloudinary: {e}")
        raise RuntimeError(f"Cloudinary upload failed: {str(e)}")
