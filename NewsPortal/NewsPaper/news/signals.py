from allauth.account.signals import user_signed_up
from django.dispatch import receiver
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.conf import settings
from django.db.models.signals import post_save
from .models import Post

@receiver(user_signed_up)
def send_welcome_email(request, user, **kwargs):
    subject = 'Добро пожаловать на News Portal!'
    html_message = render_to_string('emails/welcome.html', {'user': user})
    try:
        send_mail(
            subject=subject,
            message='',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )
        print(f'Приветственное письмо отправлено {user.email}')
    except Exception as e:
        print(f'Ошибка отправки приветственного письма {user.email}: {e}')


@receiver(post_save, sender=Post)
def notify_subscribers_new_post(sender, instance, created, **kwargs):
    """
    Отправляет уведомления подписчикам категории при создании новой новости
    """
    if created:  # Только при создании новой новости
        # Получаем категории новости
        categories = instance.categories.all()
        
        for category in categories:
            # Получаем всех подписчиков категории
            subscribers = category.subscribers.all()
            
            for subscriber in subscribers:
                # Формируем тему письма
                subject = f'Новая новость в категории "{category.name}": {instance.title}'
                
                # Формируем HTML-содержимое письма
                html_message = render_to_string('emails/new_post.html', {
                    'username': subscriber.username,
                    'post': instance,
                    'category': category,
                })
                
                # Отправляем письмо
                try:
                    send_mail(
                        subject=subject,
                        message='',  # Пустое текстовое сообщение
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[subscriber.email],
                        html_message=html_message,
                        fail_silently=False,
                    )
                    print(f'Уведомление отправлено подписчику {subscriber.email} о новой новости "{instance.title}"')
                except Exception as e:
                    print(f'Ошибка отправки уведомления подписчику {subscriber.email}: {e}')
