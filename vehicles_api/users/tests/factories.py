from typing import Any

from factory import Faker
from factory import post_generation
from factory.django import DjangoModelFactory

from vehicles_api.users.models import User


# A plain function, because factory_boy passes the built user as the first argument,
# not the factory that a method's `self` is typed as.
def _set_password(user: User, create: bool, extracted: str | None, **kwargs: Any):  # noqa: FBT001
    password = (
        extracted
        if extracted
        else Faker(
            "password",
            length=42,
            special_chars=True,
            digits=True,
            upper_case=True,
            lower_case=True,
        ).evaluate(None, None, extra={"locale": None})
    )
    user.set_password(password)
    if create:
        user.save()


class UserFactory(DjangoModelFactory[User]):
    username = Faker("user_name")
    email = Faker("email")
    name = Faker("name")
    password = post_generation(_set_password)

    class Meta:
        model = User
        django_get_or_create = ["username"]
        # The password hook saves the user itself.
        skip_postgeneration_save = True
