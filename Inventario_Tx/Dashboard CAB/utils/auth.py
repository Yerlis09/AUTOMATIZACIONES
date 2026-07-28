from flask import session
from flask_login import login_user, UserMixin
import ldap3
from ldap3 import Server, Connection, NTLM, ALL

import config as cfg
import database as db


class User(UserMixin):
    def __init__(self, username):
        self.id = username

    @staticmethod
    def get(username):
        return User(username)

    @staticmethod
    def validate_user(username, password):
        auth_msg = ''
        conn = None
        try:
            # Define the server and connection
            ad_server = Server(cfg.AD_SERVER, use_ssl=True, get_info=ALL)
            conn = Connection(ad_server, user=f'DOMAIN\\{username}', password=password,
                              authentication=NTLM, auto_bind=True)

            # Check if the connection was successful
            if conn.bound:
                auth_msg = 'Successfully authenticated'
                print(auth_msg)

                search_base = cfg.SEARCH_BASE
                search_filter = f'(sAMAccountName={username})'
                search_attributes = ['displayName', 'mail']

                conn.search(search_base, search_filter,
                            attributes=search_attributes)

                if conn.entries:
                    user_entry = conn.entries[0]
                    # Create a User object with additional information
                    user = User(username)
                    login_user(user)
                    session['username'] = username
                    session['displayname'] = user_entry.displayName.value
                    session['email'] = user_entry.mail.value
                    # Insert Log Event
                    db.insert_log_event(1, 1, user_entry.displayName.value)
                else:
                    auth_msg = 'User not found in directory'

        except ldap3.core.exceptions.LDAPBindError:
            print('Error: automatic bind not successful - invalidCredentials')
            auth_msg = 'Usuario o contraseña incorrectos'
        except ldap3.core.exceptions.LDAPSocketOpenError:
            auth_msg = 'Error: unable to connect to server'
            print(auth_msg)
        finally:
            if conn and conn.bound:
                conn.unbind()
        return auth_msg
