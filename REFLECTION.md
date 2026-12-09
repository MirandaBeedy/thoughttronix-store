## Product Images

**Question 1**

During the /grill-me session, Claude asked how I wanted product images to be resized and displayed. I agreed with Claude's recommendation to preserve the original aspect ratio and only shrink images rather than enlarge them. However, I disagreed with its recommendation to crop images in the catalog and display the full image on the product detail page.

While I understood that cropping would create a more uniform appearance, I felt that customers being able to see the entire product was more important than filling the entire image frame. Instead, I chose to use consistent 4:5 frames with object-contain and a neutral background that matched the existing website design.

This allowed the catalog to maintain a consistent appearance without cutting off or distorting product images. During my manual browser verification, I was able to confirm that both portrait and landscape images were fully visible while maintaining consistent catalog layouts.

**Question 2**

Products/models.py, Lines 91-97

```python
image = models.ImageField(
    upload_to=IMAGE_UPLOAD_DIR,
    max_length=255,
    blank=True,
    validators=[validate_product_image],
    help_text=IMAGE_HELP_TEXT,
)
```

The upload_to value tells Django where to store product images within the media folder. In the code, IMAGE_UPLOAD_DIR is defined as “products” in line 21. Meaning, the uploaded images are stored in the media/products folder. 

Templates/products/manage_product_form.html, Line 13

```html
<form method="post" enctype="multipart/form-data" class="mt-2 space-y-4">
```

The enctype=”multipart/form-data” portion is needed because we are submitting an image file with other product information. Without this part of the code, the form will not send the actual image contents to the server, and Django wouldn’t be able to save the image. 

**Question 3**

1. The path where the image file is stored on disk is: `C:\Users\Randa.2\CIDM3312\thoughttronix-store\media\products\echopaw-a494d9b2.webp`

   The MEDIA_ROOT setting, located in config/settings.py, determines where uploaded files are stored. In the application, this defaults to the media folder in the project. Django combines the location with the relative file path stored in the database.

2. The value stored in the database for the image is: `products/echopaw-a494d9b2.webp`

   The ImageField, located in products/models.py, stores the relative path to the image rather than the image itself. The IMAGE_UPLOAD_DIR constant determines the subfolder, the code `name = f"{IMAGE_UPLOAD_DIR}/{self.slug}-{digest}.webp"` generates the filename using the slug and the WebP file extension. 

3. The URL the browser requests to display the image is: `/media/products/echopaw-a494d9b2.webp`

   The MEDIA_URL setting, located in config/settings.py determines the URL prefix for uploaded media files. Django combines this with the image path stored in the database to create the  URL the browser uses to access the image. 

In config/urls.py, the code `urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)` allows Django to serve uploaded media files. Connecting the media URL to the folder where the image files are stored. The browser requests an image, Django uses this route to locate the file and serve it to the browser. This only works when DEBUG is enabled and is intended for development. 

## Discount Coupons

**Question 1: Design Decision and Follow-Up**

During the design interview, I didn't really disagree with Claude or find any of the questions confusing because the options were explained clearly. One decision I thought was important was how the coupon information would be saved on orders. I chose to have the discount details saved with each order so that changing or retiring a coupon wouldn't affect previous purchases. After implementing the feature, I tested this by placing an order with a coupon, retiring that coupon, and checking that the original order total stayed the same. This helped me understand why saving the original order information matters.

**Question 2: Implementation Review and Improvement**

After reviewing the implementation, Claude identified an issue where entering a duplicate coupon code with different capitalization could cause the admin page to crash instead of displaying a validation error. I decided to fix this because staff should receive a clear message when a coupon code already exists. We made the correction and added a test to make sure the issue wouldn't happen again. This improved the reliability of the coupon management feature.

## Featured Products

The Featured Products feature starts in `products/models.py`, where the `is_featured` field was added to the Product Model. The database migration saves that new field. The `catalog.html` and `detail.html` templates check whether a product is marked as featured. If it is, the website labels the product with a Featured badge. I learned that adding a field to the model alone doesn't make it appear on the website. The templates also have to be updated in order for it to display it.

I tested the feature by marking Seraphine, SoulSear Mark I, and SoulSear Mark II as featured in Django Admin. I then checked the storefront to make sure the Featured badges appeared on the correct products. I also opened Seraphine's individual product page to confirm the badge displayed there. After making the changes, I ran `uv run pytest`, and all 164 tests passed.

One challenge I ran into was getting the Featured badges to display on the correct products. After selecting Seraphine as a featured product, I noticed that its Featured badge wasn't showing up like it was supposed to. However, Seraphine Doorbell was showing as featured even though I hadn't selected it. I decided to check the settings in Django Admin before making any changes to the code because the badges were already displaying, just not on the correct products. I wanted to make sure the issue wasn't caused by the selected checkboxes before changing something that was already working. I had to restart the admin page, and double-check the Featured checkboxes for both products. I made sure Seraphine was checked and Seraphine Doorbell was unchecked, then saved the changes and checked the storefront again. This taught me that even when the code is working correctly, I still need to verify the settings and test the website to make sure everything displays the way it's supposed to.