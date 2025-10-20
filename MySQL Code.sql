
-- API to SQL - Practice - MySQL Part
	
	
-- 1. Create Premier League db as per the df

	CREATE DATABASE IF NOT EXISTS premier_league_db;
	
	USE premier_league_db;
	
	CREATE TABLE IF NOT EXISTS standings (
		season INT NOT NULL,
		position INT NOT NULL,
		team_id INT NOT NULL,
		team VARCHAR(100) NOT NULL,
		played INT NOT NULL,
		won INT NOT NULL,
		draw INT NOT NULL,
		lost INT NOT NULL,
		goals_for INT NOT NULL,
		goals_against INT NOT NULL,
		goal_diff INT NOT NULL,
		points INT NOT NULL,
		form VARCHAR(5) NOT NULL,
		PRIMARY KEY (season, team_id),
		UNIQUE KEY uniq_season_position (season, position)
	);





-- 2. Create user and grant db access

	CREATE USER IF NOT EXISTS 'pl_app_writer'@'localhost' IDENTIFIED BY 'strong_password';
	
	GRANT
		SELECT,
		INSERT,
		UPDATE,
		DELETE,
		CREATE,
		ALTER,
		DROP
	ON premier_league_db.* TO 'pl_app_writer'@'localhost';
	
	
	
	
-- RESULTS
-- After running the python script, the data from API will be upserted into SQL table and can be queried as below
	
	SELECT * FROM standings ORDER BY position