variable "retention_days" {
  type        = number
  description = "Retention period in days for routing drill reports and SHA-256 ledgers"
  default     = 365
  validation {
    condition     = var.retention_days >= 90
    error_message = "retention_days must be at least 90 days."
  }
}
