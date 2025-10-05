import strawberry
from strawberry.types import Info
from shared.app.cruds import auth as crud_auth
from edumanage_backend.app.schema import RegisterInput, LoginInput, AuthPayload, UserGQLType, MessageResponse, \
    UsernameAvailability


class AuthResolvers:
    # Step 1: Send SMS
    @strawberry.mutation
    async def send_sms(self, info: Info, phone_number: str) -> MessageResponse:
        db = info.context["db"]

        code, error = await crud_auth.create_sms_verification(db, phone_number)
        if error:
            raise Exception(error)

        # normally you’d send SMS here, but just return message
        return MessageResponse(message="SMS verification code sent successfully")

    # Step 2: Validate code
    @strawberry.mutation
    async def validate_code(self, info: Info, phone_number: str, verification_code: str) -> MessageResponse:
        db = info.context["db"]

        valid = await crud_auth.validate_code(db, phone_number, verification_code)
        if not valid:
            raise Exception("Invalid or expired code")

        return MessageResponse(message="Code is valid")

    # Step 3: Check username
    @strawberry.mutation
    async def check_username(self, info: Info, username: str) -> UsernameAvailability:
        db = info.context["db"]

        result = await crud_auth.is_username_taken(db, username)
        if result:
            raise Exception("Username already taken")

        return UsernameAvailability(available=True)

    @strawberry.mutation
    async def register_user(self, info: Info, input: RegisterInput) -> AuthPayload:
        db = info.context["db"]

        # 🔐 Step 1: Validate OTP
        valid = await crud_auth.validate_code(db, input.phone_number, input.verification_code)
        if not valid:
            raise Exception("Invalid or expired verification code")

        user, error = await crud_auth.create_user_with_role(
            db, input.phone_number, input.username, input.password, input.user_type, "edumanage", input.is_local
        )
        if error:
            raise Exception(error)

        token = crud_auth.generate_token(user)

        return AuthPayload(
            access_token=token,
            token_type="bearer",
            user=UserGQLType(
                id=user.id,
                username=user.username,
                phone_number=user.phone_number,
                user_type=user.user_type,
                user_status=user.user_status,
                is_local=user.is_local,
                created_at=user.created_at,
                updated_at=user.updated_at,
            )
        )

    @strawberry.mutation
    async def login(self, info: Info, input: LoginInput) -> AuthPayload:
        db = info.context["db"]

        user = await crud_auth.authenticate_user(db, input.identifier, input.password)
        if not user:
            raise Exception("Invalid credentials")

        token = crud_auth.generate_token(user)

        return AuthPayload(
            access_token=token,
            token_type="bearer",
            user=UserGQLType(
                id=user.id,
                username=user.username,
                phone_number=user.phone_number,
                user_type=user.user_type,
                user_status=user.user_status,
                is_local=user.is_local,
                created_at=user.created_at,
                updated_at=user.updated_at,
            )
        )
