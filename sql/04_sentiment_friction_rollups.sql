USE sa_bank_reviews_db;

INSERT INTO friction_categories (category_code, category_name, description)
VALUES
    ('CARDS_SECURITY', 'Cards & Security', 'Card visibility issues, limits, device alerts, or authentication friction'),
    ('NOTIFS_ADS', 'Notifications & Marketing', 'Push alert spam, cross-selling prompts, or irrelevant advert notifications'),
    ('STABILITY_UPDATES', 'Stability & Updates', 'Crashes, freezes, login failures, or regressions after app updates'),
    ('UX_WORKFLOW', 'UX & Complexity', 'Navigation friction, confusing menus, or requests to simplify journeys'),
    ('GENERAL_OTHER', 'General / Unclassified', 'Feedback without a specific operational friction tag or positive reviews')
ON DUPLICATE KEY UPDATE
    category_name = VALUES(category_name),
    description = VALUES(description);