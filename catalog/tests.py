from django.test import TestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from io import BytesIO
from .models import RegisteredMember, Category, Item, ItemImage


class RegisteredIdLoginTests(TestCase):
    def setUp(self):
        self.member = RegisteredMember.objects.create(
            registered_id="LOOKS-001",
            display_name="Test Member",
        )

    def test_login_requires_registered_id_only(self):
        response = self.client.post(
            reverse("registered_id_login"),
            {"registered_id": "LOOKS-001"},
        )
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(
            self.client.session["registered_member_id"],
            "LOOKS-001",
        )

    def test_unknown_registered_id_is_rejected(self):
        response = self.client.post(
            reverse("registered_id_login"),
            {"registered_id": "UNKNOWN"},
        )
        self.assertContains(response, "That registered ID was not found")
        self.assertNotIn("registered_member_id", self.client.session)

    def test_login_displays_main_navigation(self):
        response = self.client.get(reverse("registered_id_login"))

        for label in ("Clothing", "Accessories", "Collections", "Victims of Looks"):
            with self.subTest(label=label):
                self.assertContains(response, f"<summary>{label}</summary>", html=True)
        self.assertNotContains(response, "<summary>About</summary>", html=True)

    def test_catalog_navigation_links_to_category_filters(self):
        clothing = Category.objects.create(name="Shirts")
        accessory = Category.objects.create(name="Bags")
        session = self.client.session
        session["registered_member_id"] = self.member.registered_id
        session.save()

        response = self.client.get(reverse("catalog_list"))

        self.assertContains(response, f'href="/shop/?category={clothing.id}"')
        self.assertContains(response, f'href="/shop/?category={accessory.id}"')

    def test_homepage_has_no_products_and_shop_page_lists_them(self):
        item = Item.objects.create(
            name="Archive tee",
            picture="items/archive-tee.jpg",
            price="25.00",
            size="M",
            category=Category.objects.create(name="Shirts"),
        )
        session = self.client.session
        session["registered_member_id"] = self.member.registered_id
        session.save()

        home_response = self.client.get(reverse("home"))
        shop_response = self.client.get(reverse("catalog_list"))

        self.assertContains(home_response, "home-hero")
        self.assertContains(home_response, "/media/ribazalooks.jpg")
        self.assertNotContains(home_response, item.name)
        self.assertContains(shop_response, item.name)
        self.assertNotContains(shop_response, "home-hero")

    def test_product_card_includes_each_product_photo(self):
        item = Item.objects.create(
            name="Archive tee",
            picture="items/archive-tee-front.jpg",
            price="25.00",
            size="M",
            category=Category.objects.create(name="Shirts"),
        )
        ItemImage.objects.create(item=item, image="items/archive-tee-back.jpg")
        session = self.client.session
        session["registered_member_id"] = self.member.registered_id
        session.save()

        response = self.client.get(reverse("catalog_list"))

        self.assertContains(response, 'src="/media/items/archive-tee-front.jpg"')
        self.assertContains(response, 'src="/media/items/archive-tee-back.jpg"')

    def test_admin_ids_can_sign_in_as_staff(self):
        for registered_id in ("LKSdesigner", "LKSales"):
            with self.subTest(registered_id=registered_id):
                self.client.session.flush()
                member = RegisteredMember.objects.get(registered_id=registered_id)
                self.assertTrue(member.is_staff)
                self.assertTrue(member.is_active)

                response = self.client.post(
                    reverse("registered_id_login"),
                    {"registered_id": registered_id},
                )

                self.assertRedirects(response, reverse("home"))
                self.assertEqual(
                    self.client.session["registered_member_id"],
                    registered_id,
                )


class MultipleImageUploadTests(TestCase):
    def setUp(self):
        self.member = RegisteredMember.objects.create(
            registered_id="STAFF-001",
            is_staff=True,
        )
        self.category = Category.objects.create(name="Test")
        session = self.client.session
        session["registered_member_id"] = self.member.registered_id
        session.save()

    def make_image(self, name):
        output = BytesIO()
        Image.new("RGB", (10, 10), "red").save(output, format="JPEG")
        return SimpleUploadedFile(name, output.getvalue(), content_type="image/jpeg")

    def test_add_item_form_omits_status_and_quantity(self):
        response = self.client.get(reverse("add_item"))

        self.assertNotContains(response, 'name="status"')
        self.assertNotContains(response, 'name="quantity"')
        self.assertContains(response, "Or create a new category")

    def test_add_item_accepts_multiple_images(self):
        primary = self.make_image("primary.jpg")
        second = self.make_image("second.jpg")
        third = self.make_image("third.jpg")

        response = self.client.post(
            reverse("add_item"),
            {
                "name": "Multi-image item",
                "picture": primary,
                "pictures": [second, third],
                "price": "25.00",
                "size": "M",
                "category": self.category.id,
                "status": "available",
                "quantity": 1,
            },
        )

        item = Item.objects.get(name="Multi-image item")
        self.assertRedirects(response, reverse("catalog_list"))
        self.assertEqual(item.images.count(), 2)

    def test_add_item_creates_category_with_multiple_images(self):
        primary = self.make_image("new-primary.jpg")
        second = self.make_image("new-second.jpg")
        third = self.make_image("new-third.jpg")

        response = self.client.post(
            reverse("add_item"),
            {
                "name": "New-category item",
                "picture": primary,
                "pictures": [second, third],
                "price": "30.00",
                "size": "L",
                "category": "",
                "new_category": "New Category",
                "status": "out_of_stock",
                "quantity": 10,
            },
        )

        item = Item.objects.get(name="New-category item")
        self.assertRedirects(response, reverse("catalog_list"))
        self.assertEqual(item.category.name, "New Category")
        self.assertEqual(item.images.count(), 2)
        self.assertEqual(item.status, "available")
        self.assertEqual(item.quantity, 1)
