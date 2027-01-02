from typing import Dict, Any
from enum import Enum
from slideshow_view import SlideshowView
from save_progress_view import SaveProgressView
from eula_view import EulaView
from reorder_photos_view import ReorderPhotosView

class Views(Enum):
    SLIDESHOW = SlideshowView
    SAVE_PROGRESS = SaveProgressView
    EULA = EulaView
    REORDER_PHOTOS = ReorderPhotosView

class ViewManager:
    """Manages switching between different views (screens) in the app."""

    def __init__(self, background):
        """Set up all the different screens the user can see.

        Parameters
        ----------
        background : Background
            The shared background instance for text cutout effects.
        """
        self.background = background
        self.current_view_name: str = Views.SLIDESHOW.name
        self.views: Dict[str, Any] = {}
        self.view_classes = Views

        # Initialize the slideshow view
        self.switch_to(Views.SLIDESHOW.name)

    def switch_to(self, view_name: str) -> None:
        """Change which screen is showing.

        Parameters
        ----------
        view_name : str
            Name of the screen to show.
        """
        if not hasattr(self.view_classes, view_name):
            return

        view = getattr(self.view_classes, view_name).value

        if view_name == Views.SLIDESHOW.name:
            if view_name not in self.views:
                self.views[view_name] = view(self.background)
        elif view_name == Views.REORDER_PHOTOS.name:
            slideshow = self.views.get(Views.SLIDESHOW.name)
            image_loader = slideshow.image_loader if slideshow else None
            self.views[view_name] = view(self.background, image_loader=image_loader)
        else:
            self.views[view_name] = view()
        self.current_view_name = view_name

    def get_current_view(self) -> Any:
        """Get the screen that's currently showing.

        Returns
        -------
        Any
            The current view object.
        """
        if not hasattr(self.view_classes, self.current_view_name):
            return 

        return self.views.get(self.current_view_name)
