package com.system.service;

import com.system.entity.Category;
import com.system.mapper.CategoryMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class CategoryService {
    
    @Autowired
    private CategoryMapper categoryMapper;
    
    public List<Category> findAll() {
        return categoryMapper.findAll();
    }
    
    public Category findById(Long id) {
        return categoryMapper.findById(id);
    }
    
    public boolean save(Category category) {
        if (category.getId() == null) {
            return categoryMapper.insert(category) > 0;
        } else {
            return categoryMapper.update(category) > 0;
        }
    }
    
    public boolean delete(Long id) {
        return categoryMapper.deleteById(id) > 0;
    }
    
    public Map<Long, Integer> countByCategory() {
        List<Category> categories = categoryMapper.findAll();
        Map<Long, Integer> map = new HashMap<>();
        for (Category category : categories) {
            int count = categoryMapper.countInfoByCategory(category.getId());
            map.put(category.getId(), count);
        }
        return map;
    }
}

