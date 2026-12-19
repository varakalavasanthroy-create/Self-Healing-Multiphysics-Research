class AgentError(Exception):
    """An actionable configuration, evidence, or execution error."""


class ConfigurationError(AgentError):
    pass


class ContractError(AgentError):
    pass


class ApprovalError(ContractError):
    pass


class ProviderError(AgentError):
    pass


class PathSafetyError(AgentError):
    pass
