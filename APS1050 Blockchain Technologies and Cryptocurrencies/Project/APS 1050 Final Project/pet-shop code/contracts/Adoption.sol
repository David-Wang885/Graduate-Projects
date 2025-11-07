pragma solidity ^0.5.0;
pragma experimental ABIEncoderV2;

contract Adoption {
    struct Pet {
        string name;
        string breed;
        uint age;
        string location;
        address adopter;
        uint voteCount;  // Store votes for each pet
    }

    Pet[16] public pets;
    mapping(bytes32 => uint) public breedAdoptionCount;

    // Donation
    address public owner;
    mapping(address => uint) public donations;
    uint256 public totalDonations;

    constructor() public {
        pets[0] = Pet("Frieda", "Scottish Terrier", 3, "Lisco, Alabama", address(0), 0);
        pets[1] = Pet("Gina", "Scottish Terrier", 3, "Tooleville, West Virginia", address(0), 0);
        pets[2] = Pet("Collins", "French Bulldog", 2, "Freeburn, Idaho", address(0), 0);
        pets[3] = Pet("Melissa", "Boxer", 2, "Camas, Pennsylvania", address(0),0);
        pets[4] = Pet("Jeanine", "French Bulldog", 2, "Gerber, South Dakota", address(0), 0);
        pets[5] = Pet("Elvia", "French Bulldog", 3, "Innsbrook, Illinois", address(0), 0);
        pets[6] = Pet("Latisha", "Golden Retriever", 3, "Soudan, Louisiana", address(0), 0);
        pets[7] = Pet("Coleman", "Golden Retriever", 3, "Jacksonwald, Palau", address(0), 0);
        pets[8] = Pet("Nichole", "French Bulldog", 2, "Honolulu, Hawaii", address(0), 0);
        pets[9] = Pet("Fran", "Boxer", 3, "Matheny, Utah", address(0), 0);
        pets[10] = Pet("Leonor", "Boxer", 2, "Tyhee, Indiana", address(0), 0);
        pets[11] = Pet("Dean", "Scottish Terrier", 3, "Windsor, Montana", address(0), 0);
        pets[12] = Pet("Stevenson", "French Bulldog", 3, "Kingstowne, Nevada", address(0), 0);
        pets[13] = Pet("Kristina", "Golden Retriever", 4, "Sultana, Massachusetts", address(0), 0);
        pets[14] = Pet("Ethel", "Golden Retriever", 2, "Broadlands, Oregon", address(0), 0);
        pets[15] = Pet("Terry", "Golden Retriever", 2, "Dawn, Wisconsin", address(0), 0);
        owner = msg.sender;
    }


    event DonationReceived(address indexed donor, uint amount);


    function adopt(uint petId) public returns (uint) {
        require(petId >= 0 && petId < pets.length, "Pet ID is out of range");
        require(pets[petId].adopter == address(0), "Pet already adopted");

        pets[petId].adopter = msg.sender;

        bytes32 breedKey = keccak256(abi.encodePacked(pets[petId].breed));
        uint previousCount = breedAdoptionCount[breedKey];
        breedAdoptionCount[breedKey] += 1;

        require(breedAdoptionCount[breedKey] == previousCount + 1, "Breed count update failed"); // Debugging line

        return petId;
    }


    function getAdopters() public view returns (address[16] memory) {
        address[16] memory adopters;
        for (uint i = 0; i < pets.length; i++) {
            adopters[i] = pets[i].adopter;
        }
        return adopters;
    }

    function getPet(uint petId) public view returns (string memory, string memory, uint, string memory, address) {
        Pet memory pet = pets[petId];
        return (pet.name, pet.breed, pet.age, pet.location, pet.adopter);
    }

    function filterPets(string memory _breed, uint _minAge, uint _maxAge, string memory _location) public view returns (uint[] memory) {
        uint[] memory tempIds = new uint[](pets.length);
        uint count = 0;

        for (uint i = 0; i < pets.length; i++) {
            if ((keccak256(abi.encodePacked(_breed)) == keccak256(abi.encodePacked(pets[i].breed)) || bytes(_breed).length == 0) &&
                (pets[i].age >= _minAge && pets[i].age <= _maxAge) &&
                (keccak256(abi.encodePacked(_location)) == keccak256(abi.encodePacked(pets[i].location)) || bytes(_location).length == 0) &&
                pets[i].adopter == address(0)) {

                tempIds[count] = i;
                count++;
            }
        }

        uint[] memory result = new uint[](count);
        for (uint j = 0; j < count; j++) {
            result[j] = tempIds[j];
        }
        return result;
    }


    function getMostAdoptedBreed() public view returns (string memory) {
        uint maxCount = 0;
        string memory mostAdoptedBreed;
        for (uint i = 0; i < pets.length; i++) {
            if (pets[i].adopter != address(0)) {
                bytes32 breedKey = keccak256(abi.encodePacked(pets[i].breed));
                uint count = breedAdoptionCount[breedKey];
                if (count > maxCount) {
                    maxCount = count;
                    mostAdoptedBreed = pets[i].breed;
                }
            }
        }
        return mostAdoptedBreed;
    }

    function vote(uint petId) public returns (uint) {
        require(petId >= 0 && petId < pets.length, "Pet ID is out of range");

        pets[petId].voteCount += 1;
        return pets[petId].voteCount;
    }


    function getPetVoteCount(uint petId) public view returns (uint) {
        require(petId >= 0 && petId < pets.length, "Pet ID is out of range");
        return pets[petId].voteCount;
    }


    function donate() public payable {
        require(msg.value > 0, "Donation must be more than 0 ETH");
        donations[msg.sender] += msg.value;
        totalDonations += msg.value;
        emit DonationReceived(msg.sender, msg.value);
    }

    function getTotalDonations() public view returns (uint256) {
        return totalDonations;
    }


}
