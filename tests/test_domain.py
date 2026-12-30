import copy
import pytest
from rescue_dashboard.domain import PROFILES,query_for,matches,breed_counts,selected_record,validate_animal
from rescue_dashboard.repository import DemoShelter
from rescue_dashboard.dashboard import create_app,figures,table_rows

@pytest.fixture
def row(): return DemoShelter().read()[0]

@pytest.mark.parametrize('profile,expected',[('all',16),('water',3),('mountain',4),('tracking',5)])
def test_profile_counts(profile,expected): assert len(DemoShelter().read(profile))==expected

@pytest.mark.parametrize('profile',["water","mountain","tracking"])
def test_inclusive_age_boundaries_and_sex_type_rules(row,profile):
    rule=PROFILES[profile];row.update(breed=rule['breeds'][0],sex_upon_outcome=rule['sex'])
    for age,expected in [(rule['minimum']-1,False),(rule['minimum'],True),(rule['maximum'],True),(rule['maximum']+1,False)]:
        row['age_upon_outcome_in_weeks']=age;assert matches(row,profile)==expected
    row['age_upon_outcome_in_weeks']=rule['minimum'];row['animal_type']='Cat';assert not matches(row,profile)
    row['animal_type']='Dog';row['sex_upon_outcome']='Unknown';assert not matches(row,profile)
    assert query_for(profile)['age_upon_outcome_in_weeks']=={'$gte':rule['minimum'],'$lte':rule['maximum']}

def test_latest_profile_not_click_history_controls_results():
    repo=DemoShelter(); assert repo.read('water')!=repo.read('tracking'); assert len(repo.read('all'))==16
    with pytest.raises(ValueError): repo.read('typo')

def test_breed_counts_count_animals_not_breed_strings():
    counts=breed_counts(DemoShelter().read('water'));assert sum(counts.values())==3;assert counts['Newfoundland']==1

def test_selection_uses_ids_after_sorting_filtering_and_empty():
    rows=DemoShelter().read();selected=rows[2]
    assert selected_record(list(reversed(rows)),[selected['animal_id']])['animal_id']==selected['animal_id']
    assert selected_record(rows[:1],[selected['animal_id']])==rows[0]
    assert selected_record([],['missing']) is None

def test_demo_returned_rows_are_independent_copies():
    repo=DemoShelter();rows=repo.read();rows[0]['name']='Changed';assert repo.read()[0]['name']=='Willow'

@pytest.mark.parametrize('key,value',[('animal_id',''),('name',None),('breed','x'*101),('age_upon_outcome_in_weeks',-1),('age_upon_outcome_in_weeks',float('nan')),('age_upon_outcome_in_weeks',True),('location_lat',91),('location_long',-181)])
def test_invalid_records_are_rejected(row,key,value):
    row[key]=value
    with pytest.raises(ValueError): validate_animal(row)

def test_figures_handle_empty_rows_and_stable_selection():
    breeds,coords,detail=figures([],[]);assert len(breeds.data)==1;assert 'No animal' in detail;assert coords.layout.annotations
    rows=DemoShelter().read('water');_,coords,detail=figures(rows,[rows[1]['animal_id']]);assert 'Cedar' in detail;assert coords.data[0].x[0]==rows[1]['location_long']

def test_layout_and_callback_registration_without_a_notebook():
    app=create_app(DemoShelter());client=app.server.test_client()
    assert client.get('/').status_code==200;assert client.get('/_dash-layout').status_code==200;assert len(app.callback_map)==2

def test_duplicate_ids_cannot_create_ambiguous_selection(row):
    class Duplicate:
        def read(self,profile): return [copy.copy(row),copy.copy(row)]
    with pytest.raises(ValueError):table_rows(Duplicate(),'all')
