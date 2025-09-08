<?php
namespace App\Entity;

use App\Repository\InterventionRepository;
use Doctrine\ORM\Mapping as ORM;
use Symfony\Component\Validator\Constraints as Assert;

#[ORM\Entity(repositoryClass: InterventionRepository::class)]
class Intervention
{
    #[ORM\Id]
    #[ORM\GeneratedValue]
    #[ORM\Column(type: 'integer')]
    private $id;

    #[ORM\Column(type: 'string', length: 50)]
    private $reference;

    #[ORM\Column(type: 'string', length: 100)]
    #[Assert\NotBlank]
    private $nomClient;

    #[ORM\Column(type: 'string', length: 100)]
    #[Assert\NotBlank]
    private $prenomClient;

    #[ORM\Column(type: 'string', length: 255)]
    #[Assert\NotBlank]
    private $adresseClient;

    #[ORM\Column(type: 'string', length: 20)]
    #[Assert\NotBlank]
    private $telephoneClient;

    #[ORM\Column(type: 'string', length: 100)]
    #[Assert\Email]
    private $emailClient;

    #[ORM\Column(type: 'text')]
    #[Assert\NotBlank]
    private $description;

    #[ORM\Column(type: 'datetime')]
    #[Assert\NotBlank]
    private $dateIntervention;

    #[ORM\Column(type: 'string', length: 20)]
    #[Assert\Choice(['en cours', 'validée', 'terminée'])]
    private $etat;

    #[ORM\ManyToOne(targetEntity: User::class)]
    #[ORM\JoinColumn(nullable: false)]
    private $technicien;

    public function getId(): ?int { return $this->id; }
    public function getReference(): ?string { return $this->reference; }
    public function getNomClient(): ?string { return $this->nomClient; }
    public function getPrenomClient(): ?string { return $this->prenomClient; }
    public function getAdresseClient(): ?string { return $this->adresseClient; }
    public function getTelephoneClient(): ?string { return $this->telephoneClient; }
    public function getEmailClient(): ?string { return $this->emailClient; }
    public function getDescription(): ?string { return $this->description; }
    public function getDateIntervention(): ?\DateTimeInterface { return $this->dateIntervention; }
    public function getEtat(): ?string { return $this->etat; }
    public function setEtat(string $etat): self { $this->etat = $etat; return $this; }
    public function getTechnicien(): ?User { return $this->technicien; }
}