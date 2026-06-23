from gevent import monkey  # isort:skip
monkey.patch_all()  # isort:skip
import logging
import sys
import traceback

from vaultx.errors.misc import DBSchemaError, SystemPermissionError
from vaultx.logging import VaultXLogsAdapter
from vaultx.server import VaultXServer

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


def main() -> None:
    try:
        vaultx_server = VaultXServer()
    except (SystemPermissionError, DBSchemaError) as e:
        print(f'ERROR at initialization: {e!s}', file=sys.stderr)
        sys.exit(1)
    except SystemExit as e:
        if e.code is None or e.code in (0, 2):
            # exit_code 2 is for invalid arguments
            exit_code = 0 if e.code is None else e.code
            sys.exit(exit_code)
        else:
            tb = traceback.format_exc()
            log.critical(tb)
            # Only show clean error message to frontend, full traceback is in logs
            print(f'Failed to start vaultx backend: {e!s}', file=sys.stderr)
            sys.exit(1)
    except BaseException as e:
        tb = traceback.format_exc()
        log.critical(tb)
        # Only show clean error message to frontend, full traceback is in logs
        print(f'Failed to start vaultx backend: {e!s}', file=sys.stderr)
        sys.exit(1)

    vaultx_server.main()


if __name__ == '__main__':
    main()
