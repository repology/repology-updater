# Copyright (C) 2016-2021 Dmitry Marakasov <amdmi3@amdmi3.ru>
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

import pytest

from repology.config import config
from repology.packagemaker import PackageFactory
from repology.parsers.parsers.wikidata import WikidataJsonParser
from repology.repomgr import RepositoryManager
from repology.repoproc import RepositoryProcessor
from repology.yamlloader import YamlConfig


def test_parsers_regress(regtest):
    repomgr = RepositoryManager(YamlConfig.from_path(config['REPOS_DIR']))
    repoproc = RepositoryProcessor(repomgr, 'testdata', 'testdata', safety_checks=False)

    # NOTE: run the following command to canonize this test after parser or testdata update
    #
    #     pytest -k test_parsers_regress --regtest-reset
    #
    with regtest:
        map(
            print,
            sorted(
                json.dumps(package.__dict__, indent=1)
                for package in repoproc.iter_parse(reponames=['have_testdata'])
            )
        )


@pytest.mark.parametrize('versions,expected', [
    ('1|S␞2|R|X', []),
    ('1|S␞2|R|o', []),
    ('1|S␞2|R|p', []),
    ('1|S␞2|R|X␞3|R|S', ['3']),
    ('1|S␞2|X', ['1']),
])
def test_wikidata_preferred_rank(tmp_path, versions, expected):
    binding = {
        'project': {'value': 'http://www.wikidata.org/entity/Q1'},
        'projectLabel': {'value': 'Example'},
        'repology_projects': {'value': 'example'},
        'versions': {'value': versions},
    }
    path = tmp_path / 'result.json'
    path.write_text(json.dumps({'results': {'bindings': [binding]}}))

    packages = WikidataJsonParser().iter_parse(str(path), PackageFactory())
    assert [pkg.version for pkg in packages] == expected
