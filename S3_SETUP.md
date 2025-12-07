# 🌩️ S3 Cloud Sync - Setup Guide

## Quick Overview

Auto-upload processed videos, thumbnails to AWS S3 and archive originals to S3 Glacier.

**Benefits**:
- ✅ Cloud backup (disaster recovery)
- ✅ CDN distribution (fast global delivery)
- ✅ Cost-effective archiving (S3 Glacier Deep Archive ~$1/TB/month)
- ✅ Easy migration to cloud servers

---

## Prerequisites

1. **AWS Account** - Sign up at aws.amazon.com
2. **IAM User with S3 permissions**:
   - S3FullAccess OR custom policy (see below)
3. **Access Keys** (Access Key ID + Secret Access Key)

---

## Setup Steps

### 1. Create AWS IAM User

1. Go to AWS Console → IAM → Users → Create User
2. User name: `shorts-factory-uploader`
3. Attach policy: `AmazonS3FullAccess` (or custom policy below)
4. Create access key → Save **Access Key ID** and **Secret Access Key**

**Custom Policy** (minimal permissions):
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:CreateBucket",
        "s3:PutObject",
        "s3:GetObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::shorts-factory-*",
        "arn:aws:s3:::shorts-factory-*/*"
      ]
    }
  ]
}
```

### 2. Configure Credentials

Create `.env` file:
```bash
cp .env.template .env
```

Edit `.env`:
```bash
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_REGION=us-east-1
S3_BUCKET=shorts-factory-yourname
ENABLE_S3_SYNC=true
```

⚠️ **IMPORTANT**: Add `.env` to `.gitignore`!

### 3. Update Docker Compose

Edit `docker-compose.yml` to load `.env`:

```yaml
services:
  processor:
    env_file:
      - .env
    # ... rest of config
```

### 4. Rebuild and Restart

```bash
docker-compose down
docker-compose up -d --build
```

---

## Storage Classes

| Type | Storage Class | Cost | UseCase |
|------|---------------|------|---------|
| Processed Videos | STANDARD | ~$0.023/GB/month | Fast access, CDN |
| Thumbnails | STANDARD | ~$0.023/GB/month | Fast access |
| Originals | DEEP_ARCHIVE | ~$0.00099/GB/month | Long-term backup |

**Example costs** (100 GB processed):
- Processed + Thumbnails: ~$2.30/month
- Archived originals (1 TB): ~$1/month

---

## S3 Bucket Structure

```
s3://shorts-factory-yourname/
├── processed/
│   └── 2025/
│       └── 01/
│           ├── video1_shorts.mp4
│           ├── video2_shorts.mp4
├── thumbnails/
│   └── 2025/
│       └── 01/
│           ├── video1_thumb_01.jpg
│           ├── video1_thumb_02.jpg
├── archive/
│   └── 2025/
│       └── 01/
│           ├── video1.mp4 (DEEP_ARCHIVE)
```

---

## Testing

1. Drop video into `inbox/`
2. Check logs:
   ```bash
   docker logs -f shorts-processor
   ```
3. Should see:
   ```
   [S3] Uploaded processed/2025/01/video_shorts.mp4 (25.13 MB) - STANDARD
   [S3] Uploaded thumbnails/2025/01/video_thumb_01.jpg (0.27 MB) - STANDARD
   [S3] Uploaded archive/2025/01/video.mp4 (25.00 MB) - DEEP_ARCHIVE
   ```

4. Verify in AWS Console → S3 → Browse bucket

---

## CloudFront CDN (Optional)

For faster global delivery:

1. AWS Console → CloudFront → Create Distribution
2. Origin: Your S3 bucket
3. Add `CLOUDFRONT_DOMAIN=d1234567890.cloudfront.net` to `.env`
4. Videos accessible at: `https://d1234567890.cloudfront.net/processed/...`

---

## Cost Optimization

**Tips to save money**:
1. Use S3 Lifecycle Rules to auto-delete old files
2. Enable S3 Intelligent-Tiering for automatic cost optimization
3. Compress videos before upload (already done!)
4. Use CloudFront to reduce S3 GET requests

**Expected monthly costs** (moderate use):
- Storage: $2-5
- Data transfer (with CF): ~$0.50
- **Total**: ~$3-6/month for 100-200 videos

---

## Disable S3 Sync

Set in `.env`:
```bash
ENABLE_S3_SYNC=false
```

Or remove `.env` entirely - defaults to disabled.

---

*Cloud backup • Global CDN • Cost-effective archiving* 🌩️
