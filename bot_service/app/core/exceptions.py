class BaseBotException(Exception):
    pass

class InvalidTokenError(BaseBotException):
    pass

class TokenExpiredError(BaseBotException):
    pass
