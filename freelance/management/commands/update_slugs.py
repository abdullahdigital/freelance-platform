from django.core.management.base import BaseCommand
from django.utils.text import slugify
from freelance.models import Category

class Command(BaseCommand):
    help = 'Update slugs for all categories based on current names'

    def handle(self, *args, **kwargs):
        categories = Category.objects.all()
        for category in categories:
            # Regenerate slug based on the current name, even if the slug already exists
            base_slug = slugify(category.name)
            slug = base_slug
            num = 1
            while Category.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{num}"
                num += 1
            category.slug = slug
            category.save()

        self.stdout.write(self.style.SUCCESS('Successfully updated slugs for all categories'))
