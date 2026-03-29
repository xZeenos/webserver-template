import os


def read_secret(secret_name: str, required: bool = True) -> str | None:
    # Check environment variable first
    env_var = secret_name.upper()
    value = os.environ.get(env_var)
    if value:
        return value.strip()

    # Fall back to secrets/ directory file
    secrets_dir = "secrets"
    try:
        with open(os.path.join(secrets_dir, secret_name)) as f:
            return f.read().strip()
    except OSError:
        if required:
            raise RuntimeError(
                f"Could not read secret '{secret_name}': "
                f"no env var {env_var} and no file secrets/{secret_name} found."
            )
        return None
