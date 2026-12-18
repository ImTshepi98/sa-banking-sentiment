USE sa_bank_reviews_db;

INSERT IGNORE INTO bank_metadata (bank_label, platform, country_code, sampling_notes)
VALUES
    ('Bank A', 'Google Play', 'ZA', 'Anonymized SA banking app; recent newest-sorted sample'),
    ('Bank B', 'Google Play', 'ZA', 'Anonymized SA banking app; recent newest-sorted sample'),
    ('Bank C', 'Google Play', 'ZA', 'Anonymized SA banking app; recent newest-sorted sample'),
    ('Bank D', 'Google Play', 'ZA', 'Anonymized SA banking app; recent newest-sorted sample'),
    ('Bank E', 'Google Play', 'ZA', 'Anonymized SA banking app; recent newest-sorted sample');