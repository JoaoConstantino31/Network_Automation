# Network Automation and Software-Defined Networking Platform

A university project developed for the **Network Automation Administration** course at **ISEL**, focused on modern network automation techniques, Software-Defined Networking (SDN), and infrastructure provisioning across multi-vendor environments.

The project explores different approaches to network automation, ranging from SDN controllers to infrastructure-as-code tools, demonstrating how repetitive network management tasks can be automated to improve scalability, consistency, and operational efficiency.

## Objectives

* Explore Software-Defined Networking (SDN) concepts.
* Automate network provisioning using Python.
* Configure multi-vendor network infrastructures.
* Apply Infrastructure-as-Code principles.
* Reduce manual configuration effort through automation.
* Compare different network automation approaches and tools.

## Features

### Software-Defined Networking (SDN)

* Deployment of an SDN environment using **ONOS** and **Containernet**.
* Network topology virtualization with Docker containers.
* OpenFlow-based forwarding.
* Intent-based networking.
* Flow rule management and network resilience testing.

### Network Provisioning with Python

* Automatic discovery of Cisco routers.
* Automated interface configuration.
* Dynamic IP address assignment.
* Automatic OSPF deployment.
* Configuration generation from JSON templates.

### Multi-Vendor Network Automation

* Virtual network deployment using **Containerlab**.
* Support for Cisco, Arista, Nokia and MikroTik devices.
* Configuration generation using **Jinja2** templates.
* Device management through **NAPALM**.
* Collection of operational information from network devices.

### Infrastructure Automation with Ansible

* Automated provisioning using Ansible Playbooks.
* Network configuration validation.
* Automated maintenance tasks.
* Repeatable and scalable deployments.

## Technologies

* Python
* Docker
* Containerlab
* Containernet
* ONOS
* OpenFlow
* Ansible
* Jinja2
* NAPALM
* JSON
* YAML
* Cisco IOS
* Arista EOS
* Nokia SR Linux
* MikroTik RouterOS

## Project Structure

```
Part 1 – Software Defined Networking
│
├── ONOS Controller
├── Containernet
├── OpenFlow
└── Intent-Based Networking

Part 2 – Custom Network Automation
│
├── Python Automation Scripts
├── JSON Configuration Files
└── Cisco Device Provisioning

Part 3 – Multi-Vendor Automation
│
├── Containerlab
├── Jinja2 Templates
├── NAPALM
└── Network State Collection

Part 4 – Infrastructure Automation
│
├── Ansible Playbooks
├── Automated Provisioning
└── Configuration Validation
```

## Learning Outcomes

Throughout this project, the following practical skills were developed:

* Software-Defined Networking (SDN)
* Network Automation
* Infrastructure as Code (IaC)
* Multi-vendor network management
* Python scripting for network administration
* Network virtualization
* Configuration management
* REST-based automation workflows
* Scalable infrastructure deployment


This repository contains the source code, automation scripts, templates, and configuration files developed during the project.
