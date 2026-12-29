from pydantic import BaseModel, ConfigDict


class StressScenario(BaseModel):
    model_config = ConfigDict(strict=True)

    deposit_runoff: float
    loan_default: float
    interest_rate_shock: float
