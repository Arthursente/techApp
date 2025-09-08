<?php

namespace App\Form;

use App\Entity\Intervention;
use App\Entity\User;
use Symfony\Bridge\Doctrine\Form\Type\EntityType;
use Symfony\Component\Form\AbstractType;
use Symfony\Component\Form\Extension\Core\Type\ChoiceType;
use Symfony\Component\Form\Extension\Core\Type\DateType;
use Symfony\Component\Form\Extension\Core\Type\EmailType;
use Symfony\Component\Form\Extension\Core\Type\SubmitType;
use Symfony\Component\Form\Extension\Core\Type\TextareaType;
use Symfony\Component\Form\Extension\Core\Type\TextType;
use Symfony\Component\Form\FormBuilderInterface;
use Symfony\Component\OptionsResolver\OptionsResolver;

class InterventionType extends AbstractType
{
    public function buildForm(FormBuilderInterface $builder, array $options)
    {
        $builder
            ->add('reference', TextType::class)
            ->add('nomClient', TextType::class, ['label' => 'Nom du client'])
            ->add('prenomClient', TextType::class, ['label' => 'Prénom du client'])
            ->add('adresseClient', TextType::class, ['label' => 'Adresse du client'])
            ->add('telephoneClient', TextType::class, ['label' => 'Téléphone du client'])
            ->add('emailClient', EmailType::class, ['label' => 'Email du client'])
            ->add('description', TextareaType::class)
            ->add('dateIntervention', DateType::class, [
                'widget' => 'single_text',
            ])
            ->add('etat', ChoiceType::class, [
                'choices' => [
                    'En cours' => 'en cours',
                    'Validée' => 'validée',
                    'Terminée' => 'terminée',
                ],
            ])
            ->add('technicien', EntityType::class, [
                'class' => User::class,
                'choice_label' => function (User $user) {
                    return $user->getNom() . ' ' . $user->getPrenom();
                },
                'label' => 'Technicien',
            ])
            ->add('save', SubmitType::class, [
                'label' => 'Enregistrer',
                'attr' => ['class' => 'btn btn-primary'],
            ])
        ;
    }

    public function configureOptions(OptionsResolver $resolver)
    {
        $resolver->setDefaults([
            'data_class' => Intervention::class,
        ]);
    }
}
