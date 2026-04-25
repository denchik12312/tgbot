
class BroadcastService:
    
    def __init__(self, bot):
        self.bot = bot
    
    async def send_text_broadcast(self, users, text):
        return 0, 0
    
    async def send_photo_broadcast(self, users, photo, caption):
        return 0, 0
    
    async def send_media_group_broadcast(self, users, photos, caption):
        return 0, 0