package com.system.service;

import com.system.entity.Tag;
import com.system.mapper.InfoTagMapper;
import com.system.mapper.TagMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class TagService {
    
    @Autowired
    private TagMapper tagMapper;
    
    @Autowired
    private InfoTagMapper infoTagMapper;
    
    public List<Tag> findAll() {
        return tagMapper.findAll();
    }
    
    public Tag findById(Long id) {
        return tagMapper.findById(id);
    }
    
    public boolean save(Tag tag) {
        if (tag.getId() == null) {
            return tagMapper.insert(tag) > 0;
        } else {
            return tagMapper.update(tag) > 0;
        }
    }
    
    @Transactional
    public boolean delete(Long id) {
        infoTagMapper.deleteByTagId(id);
        return tagMapper.deleteById(id) > 0;
    }
    
    public Map<Long, Integer> countByTag() {
        List<Tag> tags = tagMapper.findAll();
        Map<Long, Integer> map = new HashMap<>();
        for (Tag tag : tags) {
            int count = tagMapper.countInfoByTag(tag.getId());
            map.put(tag.getId(), count);
        }
        return map;
    }
}

