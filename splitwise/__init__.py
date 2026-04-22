"""Splitwise Python SDK

Splitwise Python SDK provides a simple interface to access splitwise APIs

    Typical usage:

    >>> s = Splitwise("consumer_key", "consumer_secret")
    >>> s.setAccessToken(access_token)
    >>> s.getCurrentUser().getId()
    78322
    >>> expense = Expense()
    >>> expense.setGroupId("19433671")
    >>> expense.setSplitEqually()
    >>> expense.setCost("10")
    >>> created_expense, errors = s.createExpense(expense)
    >>> created_expense.getId()
    897763

"""
import json
import io
from splitwise.user import User, Friend, CurrentUser
from splitwise.currency import Currency
from splitwise.group import Group
from splitwise.category import Category
from splitwise.expense import Expense
from splitwise.comment import Comment
from splitwise.notification import Notification
from splitwise.error import SplitwiseError
from requests_oauthlib import OAuth1, OAuth2Session, OAuth2
from requests import Request, sessions
from splitwise.exception import (SplitwiseException,
                                 SplitwiseUnauthorizedException,
                                 SplitwiseBadRequestException,
                                 SplitwiseNotAllowedException,
                                 SplitwiseNotFoundException
                                 )

from .__version__ import __version__  # noqa: F401

try:
    from urlparse import parse_qs  # Python 2.x
    from urllib import urlencode
except ImportError:  # Python 3
    from urllib.parse import parse_qs, urlencode


class Splitwise(object):
    """ The Splitwise class that provides all the functionality.

    Attributes:
        consumer_key(str): Consumer Key provided by Splitwise.
        consumer_secret(str): Consumer Secret provided by Splitwise.
        auth(:obj:`requests.AuthBase`, optional): A request.AuthBase object that defines an auth.
    """

    SPLITWISE_BASE_URL = "https://secure.splitwise.com/"
    SPLITWISE_VERSION = "v3.0"
    OAUTH_BASE_URL = "https://www.splitwise.com/"
    # URLs to make the request
    REQUEST_TOKEN_URL = SPLITWISE_BASE_URL+"api/" + \
        SPLITWISE_VERSION+"/get_request_token"
    ACCESS_TOKEN_URL = SPLITWISE_BASE_URL+"api/" + \
        SPLITWISE_VERSION+"/get_access_token"
    AUTHORIZE_URL = SPLITWISE_BASE_URL + \
        "authorize"
    OAUTH_AUTHORIZE_URL = OAUTH_BASE_URL + "oauth/" \
        "authorize"
    OAUTH2_TOKEN_URL = OAUTH_BASE_URL + "oauth/" \
        "token"
    GET_CURRENT_USER_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/get_current_user"
    GET_USER_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/get_user"
    UPDATE_USER_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/update_user"
    GET_FRIENDS_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/get_friends"
    GET_GROUPS_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/get_groups"
    GET_GROUP_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/get_group"
    GET_CURRENCY_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/get_currencies"
    GET_CATEGORY_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/get_categories"
    GET_EXPENSES_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/get_expenses"
    GET_EXPENSE_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/get_expense"
    CREATE_EXPENSE_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/create_expense"
    UPDATE_EXPENSE_URL = SPLITWISE_BASE_URL + \
        "api/" + SPLITWISE_VERSION + "/update_expense"
    DELETE_EXPENSE_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/delete_expense"
    CREATE_GROUP_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/create_group"
    ADD_USER_TO_GROUP_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/add_user_to_group"
    DELETE_GROUP_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/delete_group"
    GET_COMMENTS_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/get_comments"
    CREATE_COMMENT_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/create_comment"
    GET_NOTIFICATIONS_URL = SPLITWISE_BASE_URL + \
        "api/"+SPLITWISE_VERSION+"/get_notifications"

    debug = False

    def __init__(self, consumer_key, consumer_secret, access_token=None, oauth2_access_token=None, api_key=None):
        """

        Args:
            consumer_key(str): Consumer Key provided by Spliwise
            consumer_secret(str): Consumer Secret provided by Splitwise
            access_token(:obj:`dict`, optional): Access Token is a combination of
                                        oauth_token and oauth_token_secret
            oauth2_access_token(:obj:`dict`, optional): OAuth2 Access Token is a combination of
                                        access_token and token_type
            api_key(str, optional):  API key provided by Splitwise

        """
        self.consumer_key = consumer_key
        self.consumer_secret = consumer_secret
        self.auth = None
        self.api_key = api_key
        # If access token is present then set the Access token
        if access_token:
            self.setAccessToken(access_token)

        if oauth2_access_token:
            self.setOAuth2AccessToken(oauth2_access_token)

    def getOAuth2AuthorizeURL(self, redirect_uri, state=None):
        """ Provides the Authorize URL for end user's authentication

        Returns:
            tuple: tuple containing:
              auth_url(str): URL that user should be redirected to for authorization

              oauth_token_secret(str): Token secret that should be saved to redeem token
        """
        pass

    def getAuthorizeURL(self):
        """ Provides the Authorize URL for end user's authentication

        Returns:
            tuple: tuple containing:
              auth_url(str): URL that user should be redirected to for authorization

              oauth_token_secret(str): Token secret that should be saved to redeem token
        """
        pass

    def getOAuth2AccessToken(self, code, redirect_uri):
        """ Provides the OAuth1.0 access token

        Args:
            code(str): code from the query param after redirect
            redirect_uri(str): Redirect uri specified while getting code

        Returns:
            dict: dict containing:
              access_token(str): The OAuth 2.0 token

              token_type(str): The OAuth 2.0 token type
        """
        pass

    def getAccessToken(self, oauth_token, oauth_token_secret, oauth_verifier):
        """ Provides the OAuth1.0 access token

        Args:
            oauth_token(str): The OAuth 1.0 token got from the redirect URL
            oauth_token_secret(str): The OAuth 1.0 token secret got while generating the auth URL
            oauth_verifier(str): The OAuth 1.0 token verifier got from the redirect URL

        Returns:
            dict: dict containing:
              oauth_token(str): The OAuth 1.0 token

              oauth_token_secret(str): The OAuth 1.0 token secret
        """
        pass

    def setAccessToken(self, access_token):
        """ Sets the OAuth1.0 access token, this should be done to make any authorized calls

        Args:
            access_token(:obj:`dict`): dict containing

                                oauth_token(str): The OAuth 1.0 token

                                oauth_token_secret(str): The OAuth 1.0 token secret

        """
        pass

    def setOAuth2AccessToken(self, access_token):
        """ Sets the OAuth2.0 access token, this should be done to make any authorized calls

        Args:
            access_token(:obj:`dict`): dict containing

                                access_token(str): The OAuth 2.0 token

                                token_type(str): The OAuth 2.0 token type


        """
        pass

    def __makeRequest(self, url, method="GET", data=None, auth=None, files=None):
        pass

    def __handleResponse(self, response):
        pass

    def __prepareOptionsUrl(self, options={}):
        pass

    def getCurrentUser(self):
        """ Gets the current authorized user's data

        Returns:
            :obj:`splitwise.user.CurrentUser`: CurrentUser object containing user data
        """
        pass

    def getUser(self, id):
        """ Gets the friends user's data given the ids

        Args:
            id (long): ID of the user whose information is needed

        Returns:
            :obj:`splitwise.user.User`: User object containing user data
        """
        pass

    def updateUser(self, user):
        """ Updates the user.

        Args:
            :obj:`splitwise.user.CurrentUser`: User object with atleast id set

        Returns:
            tuple: tuple containing:
              user(:obj:`splitwise.user.CurrentUser`): Object with User detail

              errors(:obj:`splitwise.error.SplitwiseError`): Object representing errors
        """
        pass

    def getFriends(self):
        """ Gets the list of users friends.

        Returns:
            :obj:`list` of :obj:`splitwise.user.Friend`: List of Friends
        """
        pass

    def getGroups(self):
        """ Gets the list of groups a user is part of.

        Returns:
            :obj:`list` of :obj:`splitwise.group.Group`: List of Groups
        """
        pass

    def getCurrencies(self):
        """ Gets the list of curriencies in Splitwise.

        Returns:
            :obj:`list` of :obj:`splitwise.currency.Currency`: List of Currency
        """
        pass

    def getCategories(self):
        """ Gets the list of categories in Splitwise.

        Returns:
            :obj:`list` of :obj:`splitwise.category.Category`: List of Category
        """
        pass

    def getGroup(self, id=0):
        """ Gets the detail of particular group a user is part of.

        Args:
            id(long, optional): ID of the group. Default value is 0, and means non-group expenses

        Returns:
            :obj:`splitwise.group.Group`: Object representing a group
        """
        pass

    def getExpenses(self,
                    offset=None,
                    limit=None,
                    group_id=None,
                    friend_id=None,
                    dated_after=None,
                    dated_before=None,
                    updated_after=None,
                    updated_before=None,
                    visible=None
                    ):
        """ Gets the list of expenses given parameters.

        Args:
            offset(int, optional): Number of expenses to be skipped
            limit(int, optional): Number of expenses to be returned
            group_id(long, optional): GroupID of the expenses
            friend_id(long, optional): ID of the friend for which expenses are required
            dated_after(str, optional): ISO 8601 Date time. Return expenses later that this date
            dated_before(str, optional): ISO 8601 Date time. Return expenses earlier than this date
            updated_after(str, optional): ISO 8601 Date time. Return expenses updated after this date
            updated_before(str, optional): ISO 8601 Date time. Return expenses updated before this date
            visible(bool, optional): Boolean to show only not deleted expenses

        Returns:
            :obj:`list` of :obj:`splitwise.expense.Expense`: List of Expense
        """
        pass

    def getExpense(self, id):
        """ Gets the detail of the expense given the expense id.

        Args:
            id(long, optional): ID of the expense.

        Returns:
            :obj:`splitwise.expense.Expense`: Object representing an expense
        """
        pass

    def createExpense(self, expense):
        """ Creates a new expense.

        Args:
            expense(:obj:`splitwise.expense.Expense`): Splitwise Expense Object.

        Returns:
            tuple: tuple containing:
              expense(:obj:`splitwise.expense.Expense`): Object with Expense detail

              errors(:obj:`splitwise.error.SplitwiseError`): Object representing errors
        """
        pass

    def updateExpense(self, expense):
        """ Updates an existing expense.

        Args:
            expense(:obj:`splitwise.expense.Expense`): Splitwise Expense Object.
            expense id must be set. Include only the fields that should be updated. null fields are ignored

        Returns:
            tuple: tuple containing:
              expense(:obj:`splitwise.expense.Expense`): Object with Expense detail

              errors(:obj:`splitwise.error.SplitwiseError`): Object representing errors
        """
        pass

    def deleteExpense(self, id):
        """ Deletes the expense with given id.

        Args:
            id(long): ID of the expense to be deleted.

        Returns:
            tuple: tuple containing:
              success(bool): True if group deleted, False otherwise

              errors(:obj:`splitwise.error.SplitwiseError`): Object representing errors
        """
        pass

    def createGroup(self, group):
        """ Creates a new Group.

        Args:
            group(:obj:`splitwise.group.Group`): Splitwise Group Object.

        Returns:
            tuple: tuple containing:
              group(:obj:`splitwise.group.Group`): Object with Group detail

              errors(:obj:`splitwise.error.SplitwiseError`): Object representing errors
        """
        pass

    def addUserToGroup(self, user, group_id):
        """ Adds a user to the group.

        Args:
            user(:obj:`splitwise.user.User`): User to be added
            group_id(long): ID of the group

        Returns:
            tuple: tuple containing:
              success(bool): True if group deleted, False otherwise

              user(:obj:`splitwise.user.Friend`): Object representing added user details

              errors(:obj:`splitwise.error.SplitwiseError`): Object representing errors
        """
        pass

    def deleteGroup(self, id):
        """ Deletes the group with given id.

        Args:
            id(long): ID of the group to be deleted.

        Returns:
            tuple: tuple containing:
              success(bool): True if group deleted, False otherwise

              errors(:obj:`splitwise.error.SplitwiseError`): Object representing errors
        """
        pass

    @staticmethod
    def __handleUppercaseBoolean(data):
        # convert the uppercase True/False to lower
        # Splitwise server considers False as true value
        pass

    @staticmethod
    def setUserArray(users, user_array):
        pass

    def getComments(self, expense_id):
        """
        Get expense comments.

        Args:
            expense_id(long): Expense Id

        Returns:
            :obj:`splitwise.comment.Comment`: Object representing a comment
        """
        pass

    def createComment(self, expense_id, content):
        """ Creates a new comment.

        Args:
            expense_id: Expense transaction on which a comment has to be made
            comment content: Content of the comment

        Returns:
            tuple: tuple containing:
              comment(:obj:`splitwise.comment.Comment`): Object with Comment detail

              errors(:obj:`splitwise.error.SplitwiseError`): Object representing errors
        """
        pass

    # TODO: Implement optional args
    def getNotifications(self, updated_since=None, limit=None):
        """
        Get notifications.

        Args:
            updated_since(string): Optional. ISO8601 Timestamp.
            limit(long): Optional. Defaults to 0

        Returns:
            :obj:`splitwise.notification.Notifications`: Object representing Notifications
        """
        pass
