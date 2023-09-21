from util.models import *
import base64


def profile_urls(request):
    try:
        
        user = request.user
        photo_url = UserProfiles.objects.filter(user=user).first().profile_pic  
        photo_urls = base64.b64encode(base64.b64decode(photo_url)).decode()  
      
        return {'photo_url': photo_urls}

    except:
        return {'photo_url':""}