CREATE DATABASE IF NOT EXISTS student_health CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE student_health;

CREATE TABLE IF NOT EXISTS submissions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  age INT NOT NULL,
  gender VARCHAR(16) NOT NULL,
  academic_pressure INT NOT NULL,
  study_satisfaction INT NOT NULL,
  sleep_duration VARCHAR(64) NOT NULL,
  dietary_habits VARCHAR(64) NOT NULL,
  study_hours INT NOT NULL,
  financial_stress INT NOT NULL,
  suicidal_thoughts VARCHAR(8) NOT NULL,
  family_history VARCHAR(8) NOT NULL,
  model_used VARCHAR(64) NOT NULL,
  predicted_label VARCHAR(32) NOT NULL,
  predicted_emoji VARCHAR(8) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
