IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = N'Weather')
BEGIN
 CREATE DATABASE WeatherDB;
END;

 
USE WeatherDB;

IF NOT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'Summaries')
BEGIN
 CREATE table Summaries
 (
 Id int identity(1,1) primary key,
 Summary nvarchar(255) not null
 );

END;

IF NOT EXISTS (SELECT Summary FROM Summaries)
BEGIN
 insert Summaries (Summary) values ('Freezing');
 insert Summaries (Summary) values ('Bracing');
 insert Summaries (Summary) values ('Chilly');
 insert Summaries (Summary) values ('Cool');
 insert Summaries (Summary) values ('Mild');
 insert Summaries (Summary) values ('Warm');
 insert Summaries (Summary) values ('Balmy');
 insert Summaries (Summary) values ('Hot');
 insert Summaries (Summary) values ('Sweltering');
 insert Summaries (Summary) values ('Scorching');
END;