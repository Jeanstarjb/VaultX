import importlib.metadata
import logging
import os
import signal

import gevent
import rsqlite

from vaultx.api.server import APIServer, RestAPI
from vaultx.args import app_args
from vaultx.db.misc import get_sqlcipher_version_string
from vaultx.logging import TRACE, VaultXLogsAdapter, add_logging_level, configure_logging
from vaultx.vaultx import VaultX

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)


class VaultXServer:
    def __init__(self) -> None:
        """Initializes the backend server
        May raise:
        - SystemPermissionError due to the given args containing a datadir
        that does not have the correct permissions
        """
        arg_parser = app_args(
            prog='vaultx',
            description=(
                'vaultx, the portfolio tracker and accounting tool that respects your privacy'
            ),
        )
        self.args = arg_parser.parse_args()
        add_logging_level('TRACE', TRACE)
        configure_logging(self.args)
        self.vaultx = VaultX(self.args)
        self.stop_event = gevent.event.Event()
        if ',' in self.args.api_cors:
            domain_list = [str(domain) for domain in self.args.api_cors.split(',')]
        else:
            domain_list = [str(self.args.api_cors)]
        self.api_server = APIServer(
            rest_api=RestAPI(vaultx=self.vaultx),
            ws_notifier=self.vaultx.vaultx_notifier,
            cors_domain_list=domain_list,
        )

    def shutdown(self) -> None:
        log.debug('Shutdown initiated')
        self.api_server.stop()
        self.stop_event.set()

    def main(self) -> None:
        # log version of some special dependencies
        log.info(f'sqlite version: {rsqlite.sqlite_version}')
        log.info(f'gevent version: {gevent.__version__}')
        log.info(f'vaultx-pysqlcipher version: {importlib.metadata.version("sqlcipher3")}')
        log.info(f'SQLCipher version: {get_sqlcipher_version_string()}')
        # disable printing hub exceptions in stderr. With using the hub to do various
        # tasks that should raise exceptions and have them handled outside the hub
        # printing them in stdout is now too much spam (and would worry users too)
        hub = gevent.hub.get_hub()
        hub.exception_stream = None
        # threadpool is used by default in gevent for DNS resolution
        # https://www.gevent.org/dns.html#configuration
        hub.threadpool_size = 6  # set 6 thinking that concurrently we conneect to RPC nodes on different chains  # noqa: E501
        hub.threadpool.maxsize = 10  # up to 10 threads can be created
        if os.name != 'nt':
            gevent.hub.signal(signal.SIGQUIT, self.shutdown)
            gevent.hub.signal(signal.SIGTERM, self.shutdown)
        else:
            # Handle the windows control signal as stated here: https://pyinstaller.org/en/stable/feature-notes.html#signal-handling-in-console-windows-applications-and-onefile-application-cleanup
            # This logic handles the signal sent from the bootloader equivalent to sigterm in
            # addition to the signals sent by windows's taskkill.
            # Research documented in https://github.com/yabirgb/vaultx-python-research
            import win32api  # pylint: disable=import-outside-toplevel  # isort:skip
            win32api.SetConsoleCtrlHandler(self.shutdown, True)

        gevent.hub.signal(signal.SIGINT, self.shutdown)
        # The api server's RestAPI starts vaultx main loop
        self.api_server.start(
            host=self.args.api_host,
            rest_port=self.args.rest_api_port,
        )
        self.stop_event.wait()
