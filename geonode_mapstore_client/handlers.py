from django.conf import settings
from geonode.base.auth import get_or_create_token
from .registry import BaseRequestConfigurationRuleHandler



class BaseConfigurationRuleHandler(BaseRequestConfigurationRuleHandler):
    """
    Base handler for configuration rules.
    """

    def get_rules(self, request):
        user = request.user
        if not user.is_authenticated:
            return []
        rules = []
        token_obj = get_or_create_token(user)
        access_token = token_obj.token

        rules.extend(
            [
                {
                    "urlPattern": f"{settings.GEOSERVER_WEB_UI_LOCATION.rstrip('/')}/.*",
                    "params": {"access_token": access_token},
                },
                {"urlPattern": f"{settings.SITEURL.rstrip('/')}/gs.*", "params": {"access_token": access_token}},
                {
                    "urlPattern": f"{settings.SITEURL.rstrip('/')}/api/v2.*",
                    "headers": {"Authorization": f"Bearer {access_token}"},
                },
            ]
        )
        return rules


GOOGLE_MAP_TILES_URL_PATTERN = r"^https://tile\.googleapis\.com/"


class GoogleMapTilesRuleHandler(BaseRequestConfigurationRuleHandler):
    """
    Passes the API key of the Google Map Tiles API to the `googletile` background layers of MapStore.
    The key is read from `settings.GOOGLE_MAP_TILES_API_KEY` (environment variable `GOOGLE_MAP_TILES_API_KEY`)
    and it is returned to all the users, anonymous ones too, because the backgrounds are visible to everyone.
    The key is visible in the browser anyway: restrict it by HTTP referrer in the Google Cloud console.
    """

    def get_rules(self, request):
        api_key = getattr(settings, "GOOGLE_MAP_TILES_API_KEY", None)
        if not api_key:
            return []
        return [{"urlPattern": GOOGLE_MAP_TILES_URL_PATTERN, "params": {"key": api_key}}]
