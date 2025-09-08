<?php

namespace App\Controller;

use App\Entity\Intervention;
use App\Entity\User;
use App\Form\InterventionType;
use App\Repository\InterventionRepository;
use App\Repository\UserRepository;
use Doctrine\ORM\EntityManagerInterface;
use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
use Symfony\Component\HttpFoundation\Request;
use Symfony\Component\HttpFoundation\Response;
use Symfony\Component\Routing\Annotation\Route;

class InterventionController extends AbstractController
{
    #[Route('/intervention/new', name: 'intervention_new')]
    public function new(Request $request, EntityManagerInterface $em, UserRepository $userRepo): Response
    {
        $intervention = new Intervention();
    $form = $this->createForm(InterventionType::class, $intervention);
        $form->handleRequest($request);

        if ($form->isSubmitted() && $form->isValid()) {
            $em->persist($intervention);
            $em->flush();
            return $this->redirectToRoute('intervention_list');
        }

        return $this->render('intervention/new.html.twig', [
            'form' => $form->createView(),
        ]);
    }

    #[Route('/intervention', name: 'intervention_list')]
    public function list(Request $request, InterventionRepository $repo, UserRepository $userRepo): Response
    {
        $technician = $request->query->get('technician');
        $state = $request->query->get('state');
        $criteria = [];
        if ($technician) $criteria['technician'] = $technician;
        if ($state) $criteria['etat'] = $state;
        $interventions = $repo->findBy($criteria);
        $technicians = $userRepo->findAll();
        return $this->render('intervention/list.html.twig', [
            'interventions' => $interventions,
            'technicians' => $technicians,
        ]);
    }

    #[Route('/intervention/{id}/validate', name: 'intervention_validate')]
    public function validate(Intervention $intervention, EntityManagerInterface $em): Response
    {
        $intervention->setEtat('validée');
        $em->flush();
        return $this->redirectToRoute('intervention_list');
    }

    #[Route('/intervention/{id}/finish', name: 'intervention_finish')]
    public function finish(Intervention $intervention, EntityManagerInterface $em): Response
    {
        $intervention->setEtat('terminée');
        $em->flush();
        return $this->redirectToRoute('intervention_list');
    }

    #[Route('/intervention/{id}/print', name: 'intervention_print')]
    public function print(Intervention $intervention): Response
    {
        return $this->render('intervention/print.html.twig', [
            'intervention' => $intervention,
        ]);
    }
}
