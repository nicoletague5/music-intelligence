"""Amazon S3 access through the AWS CLI."""
import json
import subprocess

# Change these if the bucket or AWS login changes.
BUCKET = "music-intelligence-nicole"
PROFILE = "spotify-dev"
REGION = "us-east-2"


class S3:
    """Thin wrapper over the AWS CLI. It can add objects, never replace or delete them."""

    def __init__(self, bucket=BUCKET, profile=PROFILE, region=REGION):
        self.bucket = bucket
        self.options = ["--profile", profile, "--region", region]

    def _run(self, *args):
        return subprocess.run(["aws", "s3api", *args, "--bucket", self.bucket, *self.options],
                              capture_output=True, text=True)

    def keys(self, prefix):
        result = self._run("list-objects-v2", "--prefix", prefix,
                           "--query", "Contents[].Key", "--output", "json")
        if result.returncode:
            raise RuntimeError(result.stderr.strip())
        return set(json.loads(result.stdout or "null") or [])

    def download(self, key, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        result = self._run("get-object", "--key", key, str(path))
        if result.returncode:
            raise RuntimeError(result.stderr.strip())

    def put_new(self, path, key):
        """Upload only if nothing is stored under this key."""
        result = self._run("put-object", "--key", key, "--body", str(path), "--if-none-match", "*")
        if not result.returncode:
            print(f"uploaded s3://{self.bucket}/{key}")
        elif "PreconditionFailed" in result.stderr:
            print(f"kept existing s3://{self.bucket}/{key}")
        else:
            raise RuntimeError(result.stderr.strip())
