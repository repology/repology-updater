# Copyright (C) 2026 Zaid Al Shareef <contact@zillowe.qzz.io>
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


from typing import Iterable

from repology.package import LinkType
from repology.packagemaker import NameType, PackageFactory, PackageMaker
from repology.parsers import Parser
from repology.parsers.json import iter_json_list
from repology.parsers.versions import VersionStripper


class ZoidbergJsonParser(Parser):
    def iter_parse(self, path: str, factory: PackageFactory) -> Iterable[PackageMaker]:
        normalize_version = VersionStripper().strip_right_greedy('+')

        for pkgdata in iter_json_list(path, (None,)):
            with factory.begin(pkgdata['path']) as pkg:
                pkg.add_name(pkgdata['name'], NameType.GENERIC_SRC_NAME)
                pkg.set_version(pkgdata['version'], normalize_version)
                pkg.set_rawversion(pkgdata['full_version'])
                pkg.set_summary(pkgdata['summary'])
                pkg.add_licenses(pkgdata['license'])
                pkg.add_maintainers(pkgdata['maintainer'])
                pkg.add_links(LinkType.UPSTREAM_HOMEPAGE, pkgdata['website'])
                pkg.add_links(LinkType.UPSTREAM_DOWNLOAD, pkgdata['sources'])

                # <repository>[/<group>...]/<recipe>, e.g. core/python/six
                pkg.set_subrepo(pkgdata['path'].split('/')[0])
                pkg.set_extra_field('path', pkgdata['path'])
                pkg.set_extra_field('recipe', pkgdata['path'].split('/')[-1])

                yield pkg
