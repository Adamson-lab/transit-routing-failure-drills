variable "drill_group_id" {
  type        = string
  description = "Identifier for BGP route withdrawal and flap drill injector"
}

variable "local_asn" {
  type        = number
  description = "Local autonomous system number"
  default     = 64512
}

variable "max_convergence_ms" {
  type        = number
  description = "Maximum convergence time budget in milliseconds"
  default     = 1500
}
