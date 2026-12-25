#!/usr/bin/env python3
"""AWS credential_process for GitHub Actions: a fresh OIDC role session on demand.

A rebuild of the large products (Zoomstack, Open UPRN) runs longer than the
one-hour session that aws-actions/configure-aws-credentials hands out, so the
sync job publishes through an AWS profile whose credential_process is this
script. botocore calls it again shortly before each session expires. Each call
asks the runner for a new OIDC token (the job needs `id-token: write`) and
exchanges it with STS for the org-wide Source Cooperative write role. No
secret is stored anywhere.

    [profile oidc-refresh]
    credential_process = python3 tools/oidc_credentials.py
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request

ROLE = "arn:aws:iam::939788573396:role/source-coop-portolan-mirrors"


def main() -> int:
    url = os.environ.get("ACTIONS_ID_TOKEN_REQUEST_URL")
    bearer = os.environ.get("ACTIONS_ID_TOKEN_REQUEST_TOKEN")
    if not url or not bearer:
        print("no GitHub OIDC token endpoint: run inside a job with id-token: write",
              file=sys.stderr)
        return 1
    req = urllib.request.Request(f"{url}&audience=sts.amazonaws.com",
                                 headers={"Authorization": f"Bearer {bearer}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        token = json.load(r)["value"]

    import boto3
    from botocore import UNSIGNED
    from botocore.config import Config

    sts = boto3.client("sts", region_name="us-west-2", config=Config(signature_version=UNSIGNED))
    session = (f"{os.environ.get('GITHUB_REPOSITORY', 'repo').split('/')[-1]}-"
               f"{os.environ.get('GITHUB_RUN_ID', 'local')}")
    creds = sts.assume_role_with_web_identity(
        RoleArn=ROLE, RoleSessionName=session[:64], WebIdentityToken=token,
        DurationSeconds=3600)["Credentials"]
    json.dump({"Version": 1, "AccessKeyId": creds["AccessKeyId"],
               "SecretAccessKey": creds["SecretAccessKey"],
               "SessionToken": creds["SessionToken"],
               "Expiration": creds["Expiration"].isoformat()}, sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
