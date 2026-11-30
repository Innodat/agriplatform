import pytest
from adoption import AdoptionManifest
from uuid import uuid4


def entry(identity=None):
    return {'source_org_id':str(uuid4()),'source_content_id':identity or str(uuid4()),
            'sha256':'a'*64,'size':8,'media_type':'application/pdf',
            'owner':{'application_id':'pts','kind':'application'},'associations':['pts:document:fixture']}


def test_manifest_is_closed_and_rejects_duplicate_ids():
    first=entry()
    assert len(AdoptionManifest(version=1,objects=[first]).objects)==1
    with pytest.raises(ValueError):AdoptionManifest(version=1,objects=[first,entry(first['source_content_id'])])
    with pytest.raises(ValueError):AdoptionManifest(version=1,objects=[first | {'source_url':'https://untrusted'}])


def test_unknown_or_unexpected_associations_are_rejected_before_provider():
    from adoption import AdoptionInventory,validate_inventory
    first=entry()
    manifest=AdoptionManifest(version=1,objects=[first])
    known={'source_org_id':first['source_org_id'],'source_content_id':first['source_content_id'],
           'owner':first['owner'],'associations':first['associations']}
    inventory=AdoptionInventory(version=1,sources=[known])
    validate_inventory(manifest,inventory)
    unknown=entry()
    with pytest.raises(ValueError,match='adoption_source_not_in_inventory'):
        validate_inventory(AdoptionManifest(version=1,objects=[unknown]),inventory)
    changed=first | {'associations':['pts:document:unexpected']}
    with pytest.raises(ValueError,match='adoption_association_inventory_mismatch'):
        validate_inventory(AdoptionManifest(version=1,objects=[changed]),inventory)


def test_historical_supported_id_is_preserved_canonically_and_text_requires_resolution():
    from adoption import AdoptionItem
    first=entry();identity=first['source_content_id']
    assert str(AdoptionItem.model_validate(first).source_content_id)==identity
    with pytest.raises(ValueError):AdoptionItem.model_validate(first | {'source_content_id':'legacy-opaque-text'})


def test_manifest_duplicate_association_and_invalid_owner_rejected():
    first=entry()
    with pytest.raises(ValueError):AdoptionManifest(version=1,objects=[first|{'associations':['same','same']}])
    with pytest.raises(ValueError):AdoptionManifest(version=1,objects=[first|{'owner':{'application_id':'pts','kind':'account'}}])


def test_inventory_mismatch_precedes_database_and_provider_access():
    from adoption import AdoptionInventory,adopt
    first=entry()
    inventory=AdoptionInventory(version=1,sources=[{key:value for key,value in first.items() if key in ('source_org_id','source_content_id','owner','associations')}])
    changed=first|{'owner':{'application_id':'leave','kind':'application'}}
    class ForbiddenDatabase:
        def begin(self):raise AssertionError('database accessed')
    class ForbiddenProvider:
        def seal_candidate(self,*args):raise AssertionError('provider accessed')
    with pytest.raises(ValueError,match='adoption_owner_inventory_mismatch'):
        adopt(ForbiddenDatabase(),ForbiddenProvider(),AdoptionManifest(version=1,objects=[changed]),uuid4(),inventory)


@pytest.mark.parametrize('outcome',['publish','fail'])
def test_recovery_requires_stopped_executor_and_canonical_evidence_before_access(outcome):
    import adoption
    from contracts import Owner
    class NeverDatabase:
        def begin(self):raise AssertionError('database accessed')
    owner=Owner(application_id='pts',kind='application')
    args=(NeverDatabase(),object(),owner,uuid4(),uuid4(),uuid4(),uuid4(),'a'*64) if outcome=='publish' else (NeverDatabase(),owner,uuid4(),uuid4(),uuid4(),uuid4(),'a'*64)
    selected=adoption.reconcile_finalization if outcome=='publish' else adoption.fail_finalization
    with pytest.raises(ValueError,match='recovery_stopped_executor_required'):selected(*args)
    with pytest.raises(ValueError,match='recovery_evidence_invalid'):selected(*args[:-1],'NOT-CANONICAL',executor_stopped=True)


def test_recovery_cli_is_closed_and_requires_exact_operator_inputs():
    import recovery_cli
    parser=recovery_cli.parser()
    with pytest.raises(SystemExit):parser.parse_args(['fail'])
    with pytest.raises(SystemExit):parser.parse_args(['--automatic'])
