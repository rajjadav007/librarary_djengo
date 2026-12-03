from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class BookListAuthenticationTests(TestCase):
    def test_header_and_navigation_are_hidden_on_login_and_register(self):
        for page_name in ('login', 'register'):
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))
                self.assertNotContains(response, '<nav>')
                self.assertNotContains(response, '<h2>Library Management System</h2>')
                self.assertNotContains(response, 'Book List')

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(reverse('book_list'))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.url,
            f"{reverse('login')}?next={reverse('book_list')}",
        )

    @patch('library.views.Book.get_all', return_value=[])
    def test_authenticated_user_can_view_book_list(self, get_all):
        user = get_user_model().objects.create_user(
            username='reader',
            password='test-password',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('book_list'))

        self.assertEqual(response.status_code, 200)
        get_all.assert_called_once_with('reader')

    @patch('library.views.Book.get_all', return_value=[])
    def test_login_keeps_session_for_protected_pages(self, get_all):
        user = get_user_model().objects.create_user(
            username='reader',
            password='test-password',
        )

        response = self.client.post(
            reverse('login'),
            {
                'username': 'reader',
                'password': 'test-password',
                'next': reverse('book_list'),
            },
        )

        self.assertRedirects(response, reverse('book_list'), fetch_redirect_response=False)
        for page_name in ('dashboard', 'book_list', 'add_book'):
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))
                self.assertEqual(response.status_code, 200)
        self.assertTrue(self.client.session.get('_auth_user_id'))
        self.assertEqual(get_all.call_count, 2)

    @patch('library.views.Book.get_all', return_value=[])
    def test_authenticated_user_sees_header_and_navigation_on_dashboard(self, get_all):
        user = get_user_model().objects.create_user(
            username='reader',
            password='test-password',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('dashboard'))

        self.assertContains(response, 'Library Management System')
        self.assertContains(response, 'Book List')
        self.assertContains(response, 'Logout')

    def test_logout_clears_session_and_redirects_to_login(self):
        user = get_user_model().objects.create_user(
            username='reader',
            password='test-password',
        )
        self.client.force_login(user)

        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)
        self.assertNotIn('_auth_user_id', self.client.session)
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('dashboard')}",
            fetch_redirect_response=False,
        )
