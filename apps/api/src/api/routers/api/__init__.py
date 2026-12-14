"""The HTTP API mounted at ``/api``; child packages declare access rules."""

from fastapi import params

# The access rule for every business route under ``/api``: empty because the app's gateway
# already requires a signed-in session for the whole app, so these paths are not public.
dependencies: tuple[params.Depends, ...] = ()
