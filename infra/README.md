# infra/

Sprint 3-4: core stack as code (AWS CDK or Terraform - record the choice in docs/04-architecture as an ADR).

Planned stacks (Appendix A):
- `kb`       S3 bucket (KMS) for SOPs + Bedrock Knowledge Base + vector store
- `agent`    AgentCore Runtime + Memory + Gateway (MCP tools as Lambda)
- `frontdoor` API Gateway, EventBridge, SQS + DLQ, Step Functions EOD batch
- `legacy`   S3 inbox/outbox for the mock Settlement Core
- `security` scoped IAM roles per tool/agent, Secrets Manager, Bedrock Guardrail
- `observability` CloudWatch dashboards + alarms, budgets & cost alarms (Increment 1.0/4.6)
