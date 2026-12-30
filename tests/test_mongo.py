import os,uuid
import pytest
from pymongo.errors import DuplicateKeyError
from rescue_dashboard.repository import MongoShelter,DemoShelter

@pytest.fixture
def repo():
    uri=os.getenv('MONGODB_TEST_URI')
    if not uri: pytest.skip('Explicit disposable MongoDB test URI required')
    database='portfolio_test_'+uuid.uuid4().hex
    repo=MongoShelter(uri,database)
    yield repo
    repo.client.drop_database(database);repo.close()

def test_create_read_update_delete_real_database(repo):
    row=DemoShelter().read()[0];assert repo.create(row)
    assert repo.read('water')==[row]
    updated=repo.update(row['animal_id'],{'name':'Updated'});assert updated['name']=='Updated'
    assert repo.read()[0]['name']=='Updated';assert repo.delete(row['animal_id']);assert not repo.delete(row['animal_id']);assert repo.read()==[]

def test_duplicate_ids_and_invalid_updates_leave_record_unchanged(repo):
    row=DemoShelter().read()[0];repo.create(row)
    with pytest.raises(DuplicateKeyError):repo.create(row)
    for changes in ({'animal_id':'Other'},{'$set':{}},{'location_lat':999},{}):
        with pytest.raises(ValueError):repo.update(row['animal_id'],changes)
    assert repo.read()[0]==row;assert repo.update('missing',{'name':'New'}) is None

def test_actual_mongo_filters_agree_with_demo_rules(repo):
    demo=DemoShelter()
    for row in demo.read():repo.create(row)
    for profile in ('all','water','mountain','tracking'):
        assert {r['animal_id'] for r in repo.read(profile)}=={r['animal_id'] for r in demo.read(profile)}

def test_empty_or_nontext_delete_id_is_rejected(repo):
    for value in ('',None,{}):
        with pytest.raises(ValueError):repo.delete(value)
