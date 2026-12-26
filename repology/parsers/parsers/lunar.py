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


class LunarJsonParser(Parser):
    def iter_parse(self, path: str, factory: PackageFactory) -> Iterable[PackageMaker]:
        for module in iter_json_list(path, ('modules', None)):
            # Crater contains broken modules awaiting removal.
            if module['path'].startswith('crater/'):
                continue
            if not module['version'] or module['version'] in ('git', 'dev'):
                continue

            with factory.begin(module['path']) as pkg:
                pkg.add_name(module['name'], NameType.GENERIC_SRC_NAME)
                pkg.set_version(module['version'])
                pkg.set_subrepo(module['repo'])
                pkg.set_extra_field('path', module['path'])
                pkg.add_categories(module['section'])
                pkg.set_summary(module.get('short'))
                pkg.add_links(LinkType.UPSTREAM_HOMEPAGE, module.get('website'))
                pkg.add_links(LinkType.UPSTREAM_DOWNLOAD, module.get('source'))
                yield pkg
