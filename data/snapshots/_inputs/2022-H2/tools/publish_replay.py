"""Publish the validated H2 replay while protecting the existing archive version."""
import argparse
import concurrent.futures
import hashlib
import json
import os
import time
from pathlib import Path

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError


def publish(site, bucket, prefix, distribution, archive_etag, report_dates):
    aws_key = os.environ.get('AWS_KEY')
    aws_pass = os.environ.get('AWS_PASS') or os.environ.get('AWS_SECRET')
    if not aws_key or not aws_pass:
        raise SystemExit('The AWS_KEY and AWS_PASS or AWS_SECRET runtime bindings are required')
    prefix = prefix.rstrip('/') + '/'
    session = boto3.Session(aws_access_key_id=aws_key.strip(), aws_secret_access_key=aws_pass.strip(), region_name='eu-north-1')
    options = Config(connect_timeout=10, read_timeout=35, retries={'max_attempts': 5, 'mode': 'standard'}, max_pool_connections=12)
    s3 = session.client('s3', config=options)
    archive_key = prefix + 'archive/index.html'
    current_etag = s3.head_object(Bucket=bucket, Key=archive_key)['ETag']
    if current_etag != archive_etag:
        raise SystemExit('The live archive changed since staging. Get the new version and merge again before publishing.')

    def upload(date):
        key = prefix + date + '/index.html'
        data = (site / date / 'index.html').read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        try:
            s3.put_object(Bucket=bucket, Key=key, Body=data, ContentType='text/html; charset=utf-8',
                          CacheControl='public, max-age=60, must-revalidate',
                          Metadata={'pfi-sha256': digest}, IfNoneMatch='*')
        except ClientError as error:
            if error.response['Error']['Code'] not in ('PreconditionFailed', '412'):
                raise
            actual = s3.get_object(Bucket=bucket, Key=key)['Body'].read()
            if hashlib.sha256(actual).hexdigest() != digest:
                raise RuntimeError(f'An existing report was not overwritten: {date}') from error
        return date

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        uploaded = list(executor.map(upload, report_dates))
    print(f'{len(uploaded)} dated reports verified in S3.', flush=True)
    s3.put_object(Bucket=bucket, Key=archive_key, Body=(site / 'archive' / 'index.html').read_bytes(),
                  ContentType='text/html; charset=utf-8', CacheControl='public, max-age=60, must-revalidate',
                  IfMatch=archive_etag)
    cf = session.client('cloudfront', config=options)
    stamp = str(time.time_ns())
    paths = ['/polishfi/archive*', '/polishfi/2022-*']
    invalidation = cf.create_invalidation(DistributionId=distribution,
                                          InvalidationBatch={'CallerReference': f'pfi-h2-2022-{stamp}',
                                                             'Paths': {'Quantity': len(paths), 'Items': paths}})['Invalidation']
    return {'reports': len(uploaded), 'archive_key': archive_key, 'distribution': distribution,
            'invalidation': invalidation['Id'], 'status': invalidation['Status']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('bucket')
    parser.add_argument('prefix')
    parser.add_argument('distribution')
    parser.add_argument('archive_etag_file', type=Path)
    args = parser.parse_args()
    coverage = json.loads((args.output / 'coverage.json').read_text())
    report_dates = [row['report'] for row in coverage]
    if len(report_dates) != 127 or len(set(report_dates)) != len(report_dates) or any(row['mode'] == 'missing' for row in coverage):
        raise SystemExit('Exactly 127 distinct verified H2 report pages are required')
    site = args.output / 'site' / 'polishfi'
    assert all((site / date / 'index.html').is_file() for date in report_dates)
    result = publish(site, args.bucket, args.prefix, args.distribution, args.archive_etag_file.read_text().strip(), report_dates)
    (args.output / 'publication.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
