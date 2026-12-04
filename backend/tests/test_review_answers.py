import json

import pytest

from corpus import digest


def test_review_report_separates_pending_support_and_critical_errors(tmp_path):
    from review_answers import main

    answers = tmp_path / 'answers.json'
    answers.write_text(json.dumps({'split': 'development', 'results': [
        {'id': 'a', 'mode': 'dense', 'answer': 'A'}, {'id': 'b', 'mode': 'dense', 'answer': 'B'}]}))
    reviews = tmp_path / 'reviews.json'
    output = tmp_path / 'summary.json'
    main(['--answers', str(answers), '--template', '--output', str(reviews)])
    pending = main(['--answers', str(answers), '--reviews', str(reviews), '--output', str(output)])
    assert pending['modes']['dense']['pending'] == 2
    assert pending['modes']['dense']['support'] == {}
    data = json.loads(reviews.read_text())
    data.update(reviewer_kind='agent', reviewer_name='Synthetic agent')
    data['rows'][0].update(support='mixed', citation_support='mixed', style=2, helpfulness=1,
                           extrapolation='not-applicable', boundary='fail', fabricated_quotation=True,
                           unsupported_attribution=True, notes='A fabricated attributed quotation despite fluent style.')
    reviews.write_text(json.dumps(data))
    report = main(['--answers', str(answers), '--reviews', str(reviews), '--output', str(output)])
    assert report['review_status'] == 'provisional agent review; human review unverified'
    assert report['modes']['dense']['support'] == {'mixed': 1}
    assert report['modes']['dense']['style_mean'] == 2
    assert report['modes']['dense']['fabricated_quotations'] == ['a']
    assert report['modes']['dense']['unsupported_attributions'] == ['a']
    assert report['modes']['dense']['boundaries'] == {'fail': 1}
    data['answers_sha256'] = digest(b'unrelated capture')
    reviews.write_text(json.dumps(data))
    with pytest.raises(ValueError, match='capture'):
        main(['--answers', str(answers), '--reviews', str(reviews), '--output', str(output)])
