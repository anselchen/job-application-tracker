INSERT INTO Applicants (name, email) VALUES
    ('Avery Nguyen', 'avery.nguyen@example.com'),
    ('Jordan Patel','jordan.patel@example.com'),
    ('Riley Garcia',   'riley.garcia@example.com'),
    ('Morgan Kim',     'morgan.kim@example.com'),
    ('Casey Okafor',   'casey.okafor@example.com'),
    ('Taylor Schmidt', 'taylor.schmidt@example.com'),
    ('Quinn Rossi',    'quinn.rossi@example.com'),
    ('Priya Haddad',   'priya.haddad@example.com'),
    ('Mateo Silva',    'mateo.silva@example.com'),
    ('Sofia Cohen',    'sofia.cohen@example.com');

INSERT INTO Departments (name) VALUES
    ('Engineering'),
    ('Human Resources'),
    ('Marketing'),
    ('Sales');

INSERT INTO Status (name) VALUES
    ('Applied'),
    ('Screening'), 
    ('Interview'),
    ('Offer'),
    ('Hired'),
    ('Rejected');

-- 4. Job  → jobID 1-6
INSERT INTO Job (discription, requirnment, title, salary, departmentID) VALUES
    ('Build and maintain web APIs.', 'Python, SQL, 2+ years experience', 'Backend Engineer', 95000, 1),
    ('Analyze hiring and business data.', 'SQL, Excel, statistics', 'Data Analyst', 72000, 1),
    ('Support employee relations and policy.', 'HR experience, communication', 'HR Generalist', 58000, 2),
    ('Source and screen candidates.', 'Interviewing skills', 'Recruiter', 55000, 2),
    ('Plan campaigns and social media.', 'Writing, social media tools', 'Marketing Coordinator', 50000, 3),
    ('Manage client accounts and sales.', 'Sales experience, CRM tools', 'Account Executive', 65000, 4);

INSERT INTO Applications (statusID, applied_date, userID, jobID) VALUES
    (3, '2026-09-03', 1, 1),
    (6, '2026-09-05', 1, 2),
    (5, '2026-09-10', 2, 1),
    (1, '2026-10-20', 2, 6),
    (4, '2026-09-15', 3, 2),
    (2, '2026-10-02', 3, 5),
    (3, '2026-09-22', 4, 3),
    (1, '2026-10-28', 4, 4),
    (5, '2026-09-18', 5, 4),
    (6, '2026-10-05', 5, 6),
    (1, '2026-11-01', 6, 5),
    (2, '2026-10-12', 6, 1),
    (3, '2026-10-15', 7, 6),
    (1, '2026-11-03', 7, 2),
    (6, '2026-09-25', 8, 3),
    (4, '2026-10-18', 8, 5),
    (1, '2026-11-05', 9, 1),
    (2, '2026-10-25', 9, 4),
    (5, '2026-09-28', 10, 6),
    (3, '2026-10-30', 10, 3);