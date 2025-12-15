from typing import Dict, Any
from enum import Enum
from welcome import GettingStarted
from eula import Eula
from dashboard import Dashboard
from income_category_editor import IncomeCategoryEditor
from expense_category_editor import ExpenseCategoryEditor
from transfer_category_editor import TransferCategoryEditor
from transaction_form_base import TransactionFormBase
from plaid_view import PlaidView
from mock_data_source import MockDataSource
from time_series import TimeSeries
from bulk_transaction_entry import BulkTransactionEntry

class Views(Enum):
    WELCOME = GettingStarted
    DASHBOARD = Dashboard
    INCOME = IncomeCategoryEditor
    EXPENSES = ExpenseCategoryEditor
    TRANSFERS = TransferCategoryEditor
    INCOME_TRANSACTION_EDITOR = IncomeCategoryEditor
    EXPENSES_TRANSACTION_EDITOR = ExpenseCategoryEditor
    ADD_PLANNED_TRANSACTION = TransactionFormBase
    PLAID = PlaidView
    EULA = Eula
    TIME_SERIES = TimeSeries
    BULK_TRANSACTION_ENTRY = BulkTransactionEntry

class ViewManager:
    """Manages switching between different views (screens) in the app."""

    def __init__(self, background, data_source=None):
        """Set up all the different screens the user can see.

        Parameters
        ----------
        background : Background
            The shared background instance for text cutout effects.
        data_source : MockDataSource or PlaidClient
            Data source for transactions and accounts (defaults to MockDataSource)
        """
        self.background = background
        self.data_source = data_source or MockDataSource()
        self.current_view_name: str = Views.WELCOME.name
        self.views: Dict[str, Any] = {}
        self.view_classes = Views

        # Initialize the welcome view
        self.switch_to(Views.WELCOME.name)

    def switch_to(self, view_name: str) -> None:
        """Change which screen is showing.

        Parameters
        ----------
        view_name : str
            Name of the screen to show.
        """
        if not hasattr(self.view_classes,view_name):
            return 

        view = getattr(self.view_classes, view_name).value

        self.views[view_name] = view(background=self.background)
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
