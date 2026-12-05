
## Installing npm packages and creating R2 bucket
```
npm install .
npm wrangler --version
npx wrangler r2 bucket create my-new-test-bucket
```
## Installing python packages
```
mkdir -p .python_env
python3 -m venv .python_env
source .python_env/bin/activate
pip install -r requirements.txt
```
## Setting up your environment variables
```
export R2_ACCOUNT_ID="your_account_id"
export R2_ACCESS_KEY_ID="your_access_key"
export R2_SECRET_ACCESS_KEY="your_secret_key"
```
## Uploading file
```
python3 r2_upload.py /path/to/your/file.fileext my-new-test-bucket --key releases/v1.0.0/firmware.bin
```
## Generating presigned url
```
python3 r2_purl.py my-new-test-bucket --key releases/v1.0.0/firmware.bin
```
OR (the link will expire after 24 hours)
```
python3 r2_purl.py my-new-test-bucket --key releases/v1.0.0/firmware.bin --expires 86400
```
