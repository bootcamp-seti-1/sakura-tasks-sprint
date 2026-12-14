CREATE TABLE labels (
  id INT AUTO_INCREMENT PRIMARY KEY,      
  name VARCHAR(30) NOT NULL UNIQUE,       
  color CHAR(7) NOT NULL                  
);

CREATE TABLE task_labels (
  task_id INT NOT NULL,                   
  label_id INT NOT NULL,                  
  PRIMARY KEY (task_id, label_id),        
  FOREIGN KEY (task_id)  REFERENCES tasks(id)  ON DELETE CASCADE,
  FOREIGN KEY (label_id) REFERENCES labels(id) ON DELETE CASCADE
);