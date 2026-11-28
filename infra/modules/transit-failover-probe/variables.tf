variable "probe_name" {
  type        = string
  description = "Transit gateway or cross-AZ route table failover probe name"
}

variable "region" {
  type        = string
  description = "Primary cloud region under drill"
  default     = "us-east-1"
}
