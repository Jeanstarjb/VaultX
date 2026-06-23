from gevent import monkey

monkey.patch_all()  # isort:skip

import logging
from http import HTTPStatus
from typing import Any

import gevent
from flask import Response

from vaultx.api.rest import RestAPI, api_response
from vaultx.api.server import APIServer
from vaultx.args import app_args
from vaultx.logging import TRACE, VaultXLogsAdapter, add_logging_level, configure_logging
from vaultx.vaultx import VaultX
from vaultx.server import VaultXServer

logger = logging.getLogger(__name__)
log = VaultXLogsAdapter(logger)
add_logging_level('TRACE', TRACE)


def get_well_formed_response(*_: Any) -> Response:
    """
    Gets a valid OK api response.

    Arguments passed to this function are ignored.
    """
    return api_response(result={'result': {}}, status_code=HTTPStatus.OK)


class VaultXServerMock(VaultXServer):
    def __init__(self) -> None:  # pylint: disable=super-init-not-called
        # mock entry point inherits all the cmd args of normal entry point
        arg_parser = app_args(prog='vaultx_mock', description='mocked vaultx server')

        # you can add additional cmd args
        args = arg_parser.parse_args()

        configure_logging(args)

        vaultx = VaultX(args)
        rest_api = RestAPI(vaultx)
        if ',' in args.api_cors:
            domain_list = [str(domain) for domain in args.api_cors.split(',')]
        else:
            domain_list = [str(args.api_cors)]

        self.args = args
        self.vaultx = vaultx
        self.stop_event = gevent.event.Event()

        self.api_server = APIServer(
            rest_api=rest_api,
            ws_notifier=self.vaultx.vaultx_notifier,
            cors_domain_list=domain_list,
        )

        # patch all methods except special ones and those managing state of the app
        functions_to_patch = (
            member_name
            for member_name in dir(rest_api)
            if callable(getattr(rest_api, member_name)) and
            not member_name.startswith('__') and
            member_name != 'stop'
        )

        for function_name in functions_to_patch:
            setattr(rest_api, function_name, get_well_formed_response)


if __name__ == '__main__':
    VaultXServerMock().main()
