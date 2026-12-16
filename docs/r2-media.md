
## Cloudflare R2 media

Copy and verify the existing media keys before switching both web and worker services.
Set `AWS_S3_ENDPOINT_URL` to the HTTPS account endpoint, `AWS_S3_BUCKET_NAME` to
the destination bucket, and `R2_MEDIA_HOST` to its public hostname (no scheme or path).
Use bucket-scoped `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`. Keep old URLs
working. To roll back, reconcile new writes, restore the previous S3 settings and
unset `R2_MEDIA_HOST`.
