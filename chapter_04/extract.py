from pydantic import BaseModel, Field, ValidationError


class OrderRequest(BaseModel):
    order_number: str = Field(pattern=r"^KS-\d{6}$")
    request_type: str = Field(pattern=r"^(return|refund|status|other)$")
    amount: float | None = Field(default=None, ge=0)


def extract(email: str, call_model) -> OrderRequest | None:
    """Ask for JSON, validate it, retry once with the error, else give up to a person."""
    messages = [{"role": "user", "content": f"Extract the order request as JSON:\n{email}"}]
    for _ in range(2):
        raw = call_model(messages)
        try:
            return OrderRequest.model_validate_json(raw)
        except ValidationError as err:
            messages += [
                {"role": "assistant", "content": raw},
                {"role": "user", "content": f"Invalid: {err}. Return corrected JSON only."},
            ]
    return None  # caller routes the email to the human queue
