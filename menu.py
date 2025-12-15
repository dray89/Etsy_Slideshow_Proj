from enum import Enum
from typing import Optional
from helpers import draw_rect, draw_texture, resource_path
from view_constants import ViewConstants
import gl_wrapper as gl
import webbrowser
import urllib.parse

class MenuConstants(Enum):
    """Menu sidebar configuration constants."""
    # Sidebar dimensions
    WIDTH = ViewConstants.SIDEBAR_WIDTH.value
    HEIGHT = 2000  # Large value for full coverage
    BORDER_WIDTH = 1

    # Button layout
    PADDING_LEFT = 10
    PADDING_TOP = 20
    BUTTON_IMAGE_SCALE = 1.2
    BUTTON_SPACING = 20
    BUTTON_OFFSET_X = 5
    BUTTON_OFFSET_Y = 10

    # Colors
    BG_COLOR = (1,1,1,1)  # Light warm cream
    ACTIVE_BG = (150, 150, 150, 255) # Warm cream with orange tint
    ACTIVE_TEXT = (105, 24, 0, 255)  # Warm cream with orange tint
    INACTIVE_TEXT = (130, 50, 30, 255) # Warm cream with orange tint
    BORDER_COLOR = (1, 1, 1, 1)

    SUBJECT = f"{ViewConstants.APP_NAME.value} - Support Request"
    BODY = f"""Hi,

I need help with {ViewConstants.APP_NAME.value}.

[Please describe your issue here]

---
Sent from {ViewConstants.APP_NAME.value}
"""

class Assets(Enum):
    # Menu item text images
    WELCOME = "Assets/welcome_sidebar_text.png"
    EXPENSES = "Assets/expenses_sidebar_text.png"
    INCOME = "Assets/income_sidebar_text.png"
    TRANSFERS = "Assets/transfers_sidebar_text.png"
    DASHBOARD = "Assets/dashboard_sidebar_text.png"
    ADD_PLANNED_TRANSACTION = "Assets/add_planned_sidebar_text.png"
    PLAID = "Assets/plaid_sidebar_text.png"
    CONTACT = "Assets/contact_sidebar_text.png"
  
class Sidebar:
    """Navigation sidebar with highlight on active item.

    The sidebar draws a vertical list of view names. Clicking an item
    sets it active and asks the :class:`ViewManager` to switch.
    """

    def __init__(self):
        """Initialize sidebar with default items and initial selection."""
        self.view_mgr: Optional[ViewManager] = None  # Assigned after construction
        self.active = Assets.WELCOME.name  # Default active item
        # Load menu item text images
        self.textures = self.set_textures()

    def set_textures(self):
        """Load menu item text images as OpenGL textures."""
        textures = {}
        for item in Assets:
            textures[item.name] = gl.load_texture(resource_path(item.value), transpose=True)
        return textures

    def draw(self):
        """Render the sidebar background, border, and navigation items.

        Args:
            tr (TextRenderer): Text renderer for UIText.
        """
        # Draw the big background rectangle for the whole sidebar in light gray
        draw_rect(0, 0, MenuConstants.WIDTH.value, MenuConstants.HEIGHT.value, MenuConstants.BG_COLOR.value)

        # Draw the thin gray line on the right edge of the sidebar
        draw_rect(MenuConstants.WIDTH.value - MenuConstants.BORDER_WIDTH.value, 0, MenuConstants.BORDER_WIDTH.value, MenuConstants.HEIGHT.value, MenuConstants.BORDER_COLOR.value)

        # Start at the top where the first button should go
        y = MenuConstants.PADDING_TOP.value

        # Draw a button for each menu item (Welcome, Search, Credentials, etc.)
        for name, texture in self.textures.items():
            # Check if this button is the one that's currently selected
            is_active = (name == self.active)
            height = texture[1].height// MenuConstants.BUTTON_IMAGE_SCALE.value
            width = texture[1].width// MenuConstants.BUTTON_IMAGE_SCALE.value
            # Write the button name (like "Welcome" or "Search") on the button
            draw_texture(
                texture[0],
                MenuConstants.PADDING_LEFT.value + MenuConstants.BUTTON_OFFSET_X.value,
                y + MenuConstants.BUTTON_OFFSET_Y.value,
                width,
                height
            )

            # Move down to where the next button should go
            y += height + MenuConstants.BUTTON_SPACING.value

    def handle_click(self, x: float, y: float) -> bool:
        """Handle click and update the active item if a button is hit.

        Args:
            x (float): Mouse X position.
            y (float): Mouse Y position.

        Returns:
            bool: True if a sidebar button was activated.
        """
        # If they clicked to the right of the sidebar, ignore it
        
        if x > MenuConstants.WIDTH.value:
            return False

        # Start at the top where the first button is
        btn_y = MenuConstants.PADDING_TOP.value

        # Check each button to see if they clicked on it
        for name, texture in self.textures.items():
            height = texture[1].height//MenuConstants.BUTTON_IMAGE_SCALE.value
            # Check if the click is inside this button's rectangle
            if (MenuConstants.PADDING_LEFT.value <= x <= MenuConstants.WIDTH.value - MenuConstants.PADDING_LEFT.value and
                btn_y <= y <= btn_y + height):

                # Handle Contact Support as an action (open email)
                if "CONTACT".lower() in name.lower():
                    self._open_support_email()
                    return True

                # Otherwise, switch to the view
                self.active = name.lower()
                if self.view_mgr:
                    self.view_mgr.switch_to(name)

                return True

            # Move down to where the next button is
            btn_y += height + MenuConstants.BUTTON_SPACING.value

        # They didn't click on any button
        return False

    def _open_support_email(self):
        """Open user's default email client with support email pre-filled."""
        subject = MenuConstants.SUBJECT.value
        body = MenuConstants.BODY.value
        mailto_url = f"mailto:raydebra89@gmail.com?subject={urllib.parse.quote(subject)}&body={urllib.parse.quote(body)}"
        webbrowser.open(mailto_url)


