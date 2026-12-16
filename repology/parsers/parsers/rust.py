# Copyright (C) 2026 Dmitry Marakasov <amdmi3@amdmi3.ru>
#
# This file is part of repology
#
# repology is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# repology is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with repology.  If not, see <http://www.gnu.org/licenses/>.

import json
from typing import Any, Iterable
from subprocess import Popen, PIPE

from repology.packagemaker import NameType, PackageFactory, PackageMaker
from repology.parsers import Parser
from repology.parsers.maintainers import extract_maintainers
from repology.parsers.versions import VersionStripper


class RustParser(Parser):
    _rust_updater_binary: str
    _real_parser_name: str
    _real_parser_args: Any

    def __init__(self, rust_updater_binary, real_parser_name, real_parser_args):
        self._rust_updater_binary = rust_updater_binary
        self._real_parser_name = real_parser_name
        self._real_parser_args = real_parser_args

    def iter_parse(self, path: str, factory: PackageFactory) -> Iterable[PackageMaker]:
        command  = [
            self._rust_updater_binary,
            'parse-for-python', 
            '--parser',
            self._real_parser_name,
            '--parser-options',
            str(self._real_parser_args),
            '--state-path',
            path
        ]

        with Popen(command, stdout=PIPE, text=True) as process:
            factory.log('Parsing this with Rust parser')
            for event in map(json.loads, process.stdout):
                if (package := event.get('package')) is not None:
                    with factory.begin() as pkg:
                        pkg.fill_from_rust(package)
                        yield pkg
                if (log := event.get('log')) is not None:
                    factory.log(log)
                if (exception := event.get('exception')) is not None:
                    raise RuntimeError(exception)
                if event.get('finish', False):
                    return  # success

        raise RuntimeError(f"unexpected end of parsing, process exit code {process.returncode}")
