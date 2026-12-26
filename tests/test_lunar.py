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

from repology.package import LinkType
from repology.packagemaker import PackageFactory
from repology.parsers.parsers.lunar import LunarJsonParser


def test_lunar_modules(tmp_path):
    module = {
        'repo': 'other', 'path': 'perl/File-BaseDir', 'section': 'perl',
        'name': 'File-BaseDir', 'version': '0.09', 'short': 'Example',
        'website': None, 'source': 'https://example.org/file.tar.gz',
    }
    modules = [
        module,
        dict(module, path='crater/old', name='old'),
        dict(module, version='git'),
        dict(module, version='dev'),
        dict(module, version=''),
        dict(module, path='python/astropy', section='python', name='astropy',
             website='https://example.org/', source=None),
    ]
    path = tmp_path / 'index.json'
    path.write_text(json.dumps({'modules': modules}))

    perl, python = (pkg.spawn(repo='lunar', family='lunar') for pkg in
                    LunarJsonParser().iter_parse(str(path), PackageFactory()))
    assert (perl.srcname, perl.version, perl.category) == ('File-BaseDir', '0.09', 'perl')
    assert (perl.subrepo, perl.extrafields) == ('other', {'path': 'perl/File-BaseDir'})
    assert perl.links == [(LinkType.UPSTREAM_DOWNLOAD, 'https://example.org/file.tar.gz')]
    assert (python.srcname, python.category) == ('astropy', 'python')
    assert python.links == [(LinkType.UPSTREAM_HOMEPAGE, 'https://example.org/')]
