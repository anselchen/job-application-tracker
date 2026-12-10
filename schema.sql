DROP TABLE IF EXISTS Applications;
DROP TABLE IF EXISTS Job;
DROP TABLE IF EXISTS Applicants;
DROP TABLE IF EXISTS Status;
DROP TABLE IF EXISTS Departments;

CREATE TABLE Applicants(
    userID INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE Departments (
    departmentID INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE Status (
    statusID INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);
CREATE TABLE Job (
    jobID INT AUTO_INCREMENT PRIMARY KEY,
    discription VARCHAR(1000) NOT NULL,
    requirnment VARCHAR(1000) NOT NULL,
    title VARCHAR(100) NOT NULL,
    salary INT,
    departmentID INT NOT NULL,
    FOREIGN KEY (departmentID) REFERENCES Departments(departmentID)
);

CREATE TABLE Applications (
    applicationsID INT AUTO_INCREMENT PRIMARY KEY,
    statusID INT NOT NULL,
    applied_date DATE NOT NULL,
    userID INT NOT NULL,
    jobID INT NOT NULL,
    FOREIGN KEY (userID) REFERENCES Applicants(userID),
    FOREIGN KEY (jobID) REFERENCES Job(jobID),
    FOREIGN KEY (statusID) REFERENCES Status(statusID),
    UNIQUE(userID, jobID)
);


CREATE INDEX idx_applications_date ON Applications(applied_date);
CREATE INDEX idx_applications_job_date ON Applications(jobID, applied_date);
CREATE INDEX idx_applicants_name ON Applicants(name);
