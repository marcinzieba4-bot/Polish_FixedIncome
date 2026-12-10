"""Update verified revised pages in S3, retaining archive and report version checks."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import time

import boto3
from botocore.config import Config


def publish(output, bucket, prefix, distribution, archive_etag):
    secret = os.environ.get('AWS_PASS') or os.environ['AWS_SECRET']
    session = boto3.Session(aws_access_key_id=os.environ['AWS_KEY'].strip(),
                            aws_secret_access_key=secret.strip(), region_name='eu-north-1')
    config = Config(connect_timeout=10, read_timeout=25, retries={'max_attempts': 3})
    s3 = session.client('s3', config=config)
    expected = json.loads((output / 'replacement-manifest.json').read_bytes())
    objects = {}
    prefix = prefix.rstrip('/') + '/'
    archive = prefix + 'archive/index.html'
    root = output / 'site' / 'polishfi'
    archive_before = s3.head_object(Bucket=bucket, Key=archive)
    if archive_before['ETag'] != archive_etag:
        raise SystemExit('The live archive changed. Refresh and rebase before publishing.')
    for date, checksum in sorted(expected.items()):
        key = prefix + date + '/index.html'
        obj = s3.get_object(Bucket=bucket, Key=key)
        current = obj['Body'].read()
        html = (root / date / 'index.html').read_bytes()
        if current == html:
            continue
        if hashlib.sha256(current).hexdigest() != checksum:
            raise SystemExit(f'The live {date} page changed. Refresh and reconcile before publishing.')
        objects[key] = (html, obj['ETag'])
    objects[archive] = ((root / 'archive' / 'index.html').read_bytes(), archive_etag)
    for key, (content, etag) in objects.items():
        s3.put_object(Bucket=bucket, Key=key, IfMatch=etag, Body=content, ContentType='text/html; charset=utf-8',
                      CacheControl='public, max-age=60, must-revalidate',
                      Metadata={'pfi-sha256': hashlib.sha256(content).hexdigest()})
    paths = ['/polishfi/archive*', *(f'/polishfi/{date}*' for date in sorted(expected))]
    front = session.client('cloudfront', config=config)
    invalidation = front.create_invalidation(DistributionId=distribution,
        InvalidationBatch={'CallerReference': f'pfi-2022-swap-recovery-{time.time_ns()}',
                           'Paths': {'Quantity': len(paths), 'Items': paths}})['Invalidation']
    print(f'Published {len(expected)} revised reports and the archive. Waiting for CloudFront.', flush=True)
    front.get_waiter('invalidation_completed').wait(DistributionId=distribution, Id=invalidation['Id'],
                                                    WaiterConfig={'Delay': 6, 'MaxAttempts': 22})
    return {'revised': sorted(expected), 'invalidation': invalidation['Id'], 'status': 'Completed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('bucket')
    parser.add_argument('prefix')
    parser.add_argument('distribution')
    parser.add_argument('archive_etag_file', type=Path)
    args = parser.parse_args()
    result = publish(args.output, args.bucket, args.prefix, args.distribution, args.archive_etag_file.read_text().strip())
    (args.output / 'publication.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
