resource "aws_security_group" "db" {
  name        = "cloudscale-db-sg"
  description = "Allow PostgreSQL only from the web servers"
  vpc_id      = aws_vpc.main.id

  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.web.id]
  }

  tags = {
    Name = "cloudscale-db-sg"
  }
}
resource "aws_db_subnet_group" "main" {
  name       = "cloudscale-db-subnets"
  subnet_ids = [aws_subnet.private_a.id, aws_subnet.private_b.id]

  tags = {
    Name = "cloudscale-db-subnets"
  }
}

resource "aws_db_instance" "main" {
  identifier              = "cloudscale-db"
  engine                  = "postgres"
  engine_version          = "16"
  instance_class          = "db.t3.micro"
  allocated_storage       = 20
  db_name                 = "tracker"
  username                = "tracker_admin"
  password                = var.db_password
  db_subnet_group_name    = aws_db_subnet_group.main.name
  vpc_security_group_ids  = [aws_security_group.db.id]
  publicly_accessible     = false
  multi_az                = false
  backup_retention_period = 0
  skip_final_snapshot     = true
}
